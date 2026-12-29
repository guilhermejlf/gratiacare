"""Views do contexto de trabalho (organização e unidade ativas)."""

from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar, cast

from django.db.models import Prefetch
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.comum.tenant import usar_organizacao
from apps.organizacoes.modelos import Organizacao
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade
from apps.usuarios.serializers import UsuarioSessaoSerializer
from apps.usuarios.serializers_contexto import (
    OrganizacaoContextoSerializer,
    SelecaoContextoSerializer,
    obter_contexto_persistido,
    serializar_contexto,
)

FuncaoVisao = TypeVar("FuncaoVisao", bound=Callable[..., Any])


def com_contexto_trabalho(visao: FuncaoVisao) -> FuncaoVisao:
    """Carrega o contexto persistido na sessão para o ContextVar de tenant.

    O vínculo entre sessão e usuário é validado antes de definir o ContextVar.
    A unidade selecionada também é refletida no cabeçalho interno consumido pelo
    motor de autorização, sem transformar o contexto em prova de permissão.
    """

    @wraps(visao)
    def visao_com_contexto(requisicao: Any, *args: Any, **kwargs: Any) -> Any:
        contexto = obter_contexto_persistido(requisicao)
        if contexto is None:
            return visao(requisicao, *args, **kwargs)

        requisicao.contexto_trabalho = contexto
        if contexto["unidade"] is not None:
            requisicao.META["HTTP_X_UNIDADE_ID"] = str(contexto["unidade"].pk)
        with usar_organizacao(contexto["organizacao"]):
            return visao(requisicao, *args, **kwargs)

    return cast(FuncaoVisao, visao_com_contexto)


class ContextoTrabalhoView(APIView):
    """Lista contextos disponíveis e seleciona o contexto ativo do usuário."""

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """Retorna vínculos ativos com o mínimo de dados necessário (LGPD)."""
        vinculos = (
            VinculoOrganizacao.objects.filter(
                usuario=request.user,
                estado=VinculoOrganizacao.Estado.ATIVO,
                organizacao__estado=Organizacao.Estado.ATIVA,
            )
            .select_related("organizacao")
            .prefetch_related(
                Prefetch(
                    "vinculos_unidades",
                    queryset=VinculoUnidade.objects.filter(
                        estado=VinculoUnidade.Estado.ATIVO
                    ).select_related("unidade"),
                )
            )
            .order_by("organizacao__nome", "organizacao_id")
        )
        organizacoes = []
        for vinculo in vinculos:
            unidades = [
                {"id": vinculo_unidade.unidade.pk, "nome": vinculo_unidade.unidade.nome}
                for vinculo_unidade in vinculo.vinculos_unidades.all()
                if vinculo_unidade.unidade.organizacao_id == vinculo.organizacao_id
            ]
            organizacoes.append(
                {
                    "id": vinculo.organizacao.pk,
                    "nome": vinculo.organizacao.nome,
                    "unidades": unidades,
                }
            )

        contexto_ativo = obter_contexto_persistido(request)
        return Response(
            {
                "organizacoes": OrganizacaoContextoSerializer(organizacoes, many=True).data,
                "contexto_ativo": (
                    None if contexto_ativo is None else serializar_contexto(contexto_ativo)
                ),
            }
        )

    def post(self, request: Request) -> Response:
        """Seleciona organização e, opcionalmente, unidade ativas na sessão."""
        serializer = SelecaoContextoSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        contexto = serializer.save()
        return Response(
            {"contexto_ativo": serializar_contexto(contexto)},
            status=status.HTTP_200_OK,
        )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me_com_contexto(request: Request) -> Response:
    """Retorna os dados da sessão, incluindo contexto ativo quando existir."""
    dados = dict(UsuarioSessaoSerializer(request.user).data)
    contexto = obter_contexto_persistido(request)
    if contexto is not None:
        dados["contexto_ativo"] = serializar_contexto(contexto)
    return Response(dados)
