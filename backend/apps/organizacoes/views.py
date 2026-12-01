"""Views da API de organizações.

Views magras: validação de payload no serializer e regra de negócio
no serviço `cadastrar_organizacao`.
"""

from django.core.exceptions import ValidationError
from rest_framework import status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.request import Request
from rest_framework.response import Response

from apps.organizacoes.modelos import Unidade
from apps.organizacoes.serializers import CadastroOrganizacaoSerializer
from apps.organizacoes.servicos import cadastrar_organizacao


class PermissaoAdministrativaPlataforma(BasePermission):
    """Permissão do escopo administrativo da plataforma.

    TODO(MOD-02, Fase 3): ligar a verificação real de autenticação e do
    escopo administrativo quando o módulo de usuários estiver disponível.
    Até lá o endpoint responde sem simular autenticação.
    """

    def has_permission(self, request: Request, view: object) -> bool:
        return True


def _cadastrar(request: Request) -> Response:
    """Executa o cadastro e traduz o resultado para a resposta HTTP."""
    serializer = CadastroOrganizacaoSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        organizacao = cadastrar_organizacao(**serializer.validated_data)
    except ValidationError as erro:
        detalhes = erro.message_dict if hasattr(erro, "message_dict") else {"detail": erro.messages}
        return Response(detalhes, status=status.HTTP_400_BAD_REQUEST)
    unidade = Unidade.objects.filter(organizacao=organizacao).first()
    return Response(
        {"organizacao_id": organizacao.pk, "unidade_id": unidade.pk if unidade else None},
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def cadastro_publico(request: Request) -> Response:
    """Cadastro público de organização, sem autenticação."""
    return _cadastrar(request)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([PermissaoAdministrativaPlataforma])
def cadastro_administrativo(request: Request) -> Response:
    """Cadastro administrativo realizado pela plataforma.

    Protegido pela permissão de escopo administrativo (placeholder —
    ver TODO em `PermissaoAdministrativaPlataforma`).
    """
    return _cadastrar(request)
