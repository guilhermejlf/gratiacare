"""Views do fluxo de aceite de convite e primeiro acesso.

Decisões documentadas (ver também `serializers_convite`):

- **Token inexistente → 404** com ``{"detalhe": "Convite não encontrado."}``.
- **Convite já utilizado → 410 Gone** com ``{"detalhe": "Convite já utilizado."}``:
  o recurso existiu, mas foi consumido — semanticamente mais preciso que 404
  e permite à tela orientar o convidado a fazer login. A mensagem é a mesma
  independente do estado interno, sem expor dados do contato.
- **Perfil inicial "Proprietário"**: o contato da organização é o responsável
  pelo cadastro público (MOD-01), isto é, o dono da contratação — coerente
  com o perfil predefinido de gestão total administrativa (USR-011), sem
  acesso clínico implícito.
- **E-mail já cadastrado**: o aceite vincula a organização à conta existente
  em vez de duplicar o usuário (a posse do token enviado ao e-mail é a prova
  de acesso à caixa de entrada do titular). Nesse caso a senha enviada é
  **ignorada** — não se redefine a senha de uma conta existente — e a
  resposta traz ``conta_existente: true`` para a tela orientar o login.
- Toda a operação é atômica e o contato é bloqueado com ``select_for_update``
  para impedir aceite concorrente do mesmo token.
"""

from uuid import UUID

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

from apps.organizacoes.modelos import ContatoOrganizacao
from apps.usuarios.modelos_vinculos import VinculoOrganizacao
from apps.usuarios.serializers_convite import (
    AceiteConviteSerializer,
    mascarar_email,
)

PERFIL_INICIAL_RESPONSAVEL = "Proprietário"

_RESPOSTA_NAO_ENCONTRADO = Response(
    {"detalhe": "Convite não encontrado."},
    status=status.HTTP_404_NOT_FOUND,
)
_RESPOSTA_JA_UTILIZADO = Response(
    {"detalhe": "Convite já utilizado."},
    status=status.HTTP_410_GONE,
)


def _buscar_contato(token: UUID) -> ContatoOrganizacao | None:
    return ContatoOrganizacao.objects.filter(token_convite=token).first()


@api_view(["GET"])
@permission_classes([AllowAny])
def detalhar_convite(request: Request, token: UUID) -> Response:
    """Dados mínimos para a tela de aceite (LGPD: e-mail mascarado, sem documento)."""
    contato = _buscar_contato(token)
    if contato is None:
        return _RESPOSTA_NAO_ENCONTRADO
    if contato.estado != ContatoOrganizacao.Estado.PENDENTE_VALIDACAO:
        return _RESPOSTA_JA_UTILIZADO
    return Response(
        {
            "organizacao": contato.organizacao.nome,
            "email": mascarar_email(contato.email),
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def aceitar_convite(request: Request, token: UUID) -> Response:
    """Cria a conta (ou vincula a conta existente) e consome o convite, atomicamente."""
    serializer = AceiteConviteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
        contato = ContatoOrganizacao.objects.select_for_update().filter(token_convite=token).first()
        if contato is None:
            return _RESPOSTA_NAO_ENCONTRADO
        if contato.estado != ContatoOrganizacao.Estado.PENDENTE_VALIDACAO:
            return _RESPOSTA_JA_UTILIZADO

        usuario_modelo = get_user_model()
        usuario = usuario_modelo.objects.filter(email__iexact=contato.email).first()
        conta_existente = usuario is not None
        if usuario is None:
            usuario = usuario_modelo.objects.create_user(
                username=contato.email,
                email=contato.email,
                password=serializer.validated_data["senha"],
                first_name=serializer.validated_data["nome"],
            )

        vinculo, vinculo_criado = VinculoOrganizacao.objects.get_or_create(
            usuario=usuario,
            organizacao=contato.organizacao,
            defaults={
                "estado": VinculoOrganizacao.Estado.ATIVO,
                "perfil": PERFIL_INICIAL_RESPONSAVEL,
            },
        )
        if not vinculo_criado and vinculo.estado != VinculoOrganizacao.Estado.ATIVO:
            # O convite foi emitido pela própria organização para este e-mail,
            # logo reativar o vínculo preexistente é coerente (em vez de
            # consumir o convite sem dar acesso). O perfil anterior é
            # preservado — ele expressa o papel já concedido pela organização.
            vinculo.estado = VinculoOrganizacao.Estado.ATIVO
            vinculo.save(update_fields=["estado"])
        contato.estado = ContatoOrganizacao.Estado.VALIDADO
        contato.save(update_fields=["estado"])

    return Response(
        {
            "detalhe": "Conta ativada com sucesso.",
            "conta_existente": conta_existente,
            "organizacao": contato.organizacao.nome,
        },
        status=status.HTTP_200_OK if conta_existente else status.HTTP_201_CREATED,
    )
