"""Serializers e persistência do contexto de trabalho do usuário."""

from typing import Any, TypedDict

from rest_framework import serializers
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import PermissionDenied

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade

CHAVE_SESSAO_CONTEXTO = "gratiacare.contexto_trabalho"


class ContextoResolvido(TypedDict):
    """Contexto ativo resolvido para a requisição corrente."""

    organizacao: Organizacao
    unidade: Unidade | None


class UnidadeContextoSerializer(serializers.Serializer):
    """Representação mínima de uma unidade autorizada (LGPD)."""

    id = serializers.IntegerField()
    nome = serializers.CharField()


class OrganizacaoResumoContextoSerializer(serializers.Serializer):
    """Representação mínima de uma organização no contexto ativo."""

    id = serializers.IntegerField()
    nome = serializers.CharField()


class OrganizacaoContextoSerializer(OrganizacaoResumoContextoSerializer):
    """Organização disponível com as unidades autorizadas do usuário."""

    unidades = UnidadeContextoSerializer(many=True)


class ContextoAtivoSerializer(serializers.Serializer):
    """Contexto ativo persistido na sessão do usuário."""

    organizacao = OrganizacaoResumoContextoSerializer()
    unidade = UnidadeContextoSerializer(allow_null=True)


def serializar_contexto(contexto: ContextoResolvido) -> dict[str, Any]:
    """Serializa o contexto ativo com o mínimo necessário de dados."""
    return dict(
        ContextoAtivoSerializer(
            {
                "organizacao": {
                    "id": contexto["organizacao"].pk,
                    "nome": contexto["organizacao"].nome,
                },
                "unidade": (
                    None
                    if contexto["unidade"] is None
                    else {"id": contexto["unidade"].pk, "nome": contexto["unidade"].nome}
                ),
            }
        ).data
    )


def _dados_da_sessao(requisicao: Any) -> dict[str, Any] | None:
    """Lê os dados brutos da sessão sem confiar em formato desconhecido."""
    sessao = getattr(requisicao, "session", None)
    if sessao is None:
        return None
    dados = sessao.get(CHAVE_SESSAO_CONTEXTO)
    if not isinstance(dados, dict):
        return None
    return dados


def _usuario_id_da_requisicao(requisicao: Any) -> int | None:
    """Resolve o usuário autenticado por sessão Django ou pelo token da requisição.

    O decorador de rotas executa antes da autenticação do DRF; por isso, quando
    ``request.user`` ainda é anônimo, o token do cabeçalho é consultado apenas
    para vincular o contexto persistido ao mesmo usuário da sessão.
    """
    usuario = getattr(requisicao, "user", None)
    if usuario is not None and getattr(usuario, "is_authenticated", False):
        return int(usuario.pk)

    autorizacao = getattr(requisicao, "META", {}).get("HTTP_AUTHORIZATION", "")
    esquema, separador, chave = autorizacao.partition(" ")
    if not separador or esquema.lower() != "token" or not chave:
        return None
    return Token.objects.filter(key=chave).values_list("user_id", flat=True).first()


def obter_contexto_persistido(requisicao: Any) -> ContextoResolvido | None:
    """Retorna o contexto persistido se ainda for válido para usuário e vínculos.

    A persistência fica na sessão do usuário (tabela de sessões do Django), mas
    não é tratada como prova de autorização: organização e unidade só são
    devolvidas quando os vínculos ativos ainda existem no banco.
    """
    dados = _dados_da_sessao(requisicao)
    if dados is None:
        return None
    usuario_id = _usuario_id_da_requisicao(requisicao)
    if usuario_id is None or dados.get("usuario_id") != usuario_id:
        return None

    organizacao = Organizacao.objects.filter(pk=dados.get("organizacao_id")).first()
    if organizacao is None or organizacao.estado != Organizacao.Estado.ATIVA:
        return None
    vinculo = VinculoOrganizacao.objects.filter(
        usuario_id=usuario_id,
        organizacao=organizacao,
        estado=VinculoOrganizacao.Estado.ATIVO,
    ).first()
    if vinculo is None:
        return None

    unidade = None
    unidade_id = dados.get("unidade_id")
    if unidade_id is not None:
        unidade = Unidade.objects.filter(pk=unidade_id, organizacao=organizacao).first()
        if unidade is None:
            return None
        autorizado = vinculo.vinculos_unidades.filter(
            unidade=unidade,
            estado=VinculoUnidade.Estado.ATIVO,
        ).exists()
        if not autorizado:
            return None

    return {"organizacao": organizacao, "unidade": unidade}


class SelecaoContextoSerializer(serializers.Serializer):
    """Valida e persiste a seleção de organização e unidade ativas."""

    organizacao_id = serializers.IntegerField(min_value=1)
    unidade_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        requisicao = self.context["request"]
        organizacao = Organizacao.objects.filter(pk=attrs["organizacao_id"]).first()
        if organizacao is None:
            raise serializers.ValidationError({"organizacao_id": "Organização não encontrada."})
        if organizacao.estado != Organizacao.Estado.ATIVA:
            raise PermissionDenied("Esta organização está inativa e não pode ser selecionada.")

        vinculo = VinculoOrganizacao.objects.filter(
            usuario=requisicao.user,
            organizacao=organizacao,
        ).first()
        if vinculo is None or vinculo.estado != VinculoOrganizacao.Estado.ATIVO:
            raise PermissionDenied("Você não possui vínculo ativo nesta organização.")

        unidade = None
        unidade_id = attrs.get("unidade_id")
        if unidade_id is not None:
            unidade = Unidade.objects.filter(pk=unidade_id).select_related("organizacao").first()
            if unidade is None or unidade.organizacao_id != organizacao.pk:
                raise serializers.ValidationError(
                    {"unidade_id": "Unidade inválida para a organização selecionada."}
                )
            autorizado = vinculo.vinculos_unidades.filter(
                unidade=unidade,
                estado=VinculoUnidade.Estado.ATIVO,
            ).exists()
            if not autorizado:
                raise PermissionDenied("Você não possui autorização ativa nesta unidade.")

        attrs["organizacao"] = organizacao
        attrs["unidade"] = unidade
        return attrs

    def create(self, validated_data: dict[str, Any]) -> ContextoResolvido:
        """Persiste a seleção na sessão, associada ao usuário autenticado."""
        requisicao = self.context["request"]
        organizacao = validated_data["organizacao"]
        unidade = validated_data["unidade"]
        requisicao.session[CHAVE_SESSAO_CONTEXTO] = {
            "usuario_id": requisicao.user.pk,
            "organizacao_id": organizacao.pk,
            "unidade_id": None if unidade is None else unidade.pk,
        }
        requisicao.session.modified = True
        return {"organizacao": organizacao, "unidade": unidade}
