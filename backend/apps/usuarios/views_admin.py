"""Views administrativas de usuários, vínculos, perfis e permissões.

As views são magras: validação e persistência ficam nos serializers
administrativos; o contexto de tenant é sempre o resolvido pelo motor de
autorização, evitando operações fora da organização do administrador.
"""

from typing import Any

from django.db import transaction
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.usuarios.autorizacao import PermissaoModulo, resolver_organizacao_requisicao
from apps.usuarios.modelos_sessoes import encerrar_sessoes_ativas_usuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao
from apps.usuarios.serializers_admin import (
    CadastroUsuarioAdminSerializer,
    ConcessaoPermissaoIndividualSerializer,
    DesativacaoUsuarioAdminSerializer,
    OperacaoVinculoSerializer,
    PerfilPersonalizadoAdminSerializer,
    RemocaoPermissaoIndividualSerializer,
    VinculoAlvoSerializer,
)


def _permissao_usuarios(operacao: str) -> list[BasePermission]:
    """Instancia a permissão administrativa do módulo de usuários."""
    return [PermissaoModulo("usuarios", operacao)]


def _organizacao_da_requisicao(request: Request) -> Any:
    """Retorna a organização já autorizada ou mantém a negação de acesso."""
    organizacao = resolver_organizacao_requisicao(request)
    if organizacao is None:
        raise PermissionDenied("Organização da operação não foi identificada.")
    return organizacao


class AdminUsuariosView(APIView):
    """Cadastro e desativação administrativa de usuários."""

    def get_permissions(self) -> list[BasePermission]:
        operacao = "cadastrar" if self.request.method == "POST" else "cancelar"
        return _permissao_usuarios(operacao)

    def post(self, request: Request) -> Response:
        """Cria usuário e vínculo ativo na organização do administrador."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = CadastroUsuarioAdminSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        resultado = serializer.save()
        vinculo = resultado["vinculo"]
        return Response(
            {
                "usuario_id": resultado["usuario"].pk,
                "vinculo_id": vinculo.pk,
                "estado": vinculo.estado,
            },
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request: Request) -> Response:
        """Desativa a conta sem excluir usuário, vínculo ou histórico."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = DesativacaoUsuarioAdminSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        usuario = serializer.validated_data["usuario"]
        vinculo = serializer.validated_data["vinculo"]
        with transaction.atomic():
            if usuario.is_active:
                usuario.is_active = False
                usuario.save(update_fields=["is_active"])
            if vinculo.estado == VinculoOrganizacao.Estado.ATIVO:
                vinculo.estado = VinculoOrganizacao.Estado.INATIVO
                vinculo.save(update_fields=["estado", "atualizado_em"])
            encerrar_sessoes_ativas_usuario(usuario, request=request)
        return Response({"usuario_id": usuario.pk, "ativo": usuario.is_active})


class AdminVinculosView(APIView):
    """Ativação, desativação e remoção lógica de vínculos organizacionais."""

    def get_permissions(self) -> list[BasePermission]:
        operacao = "editar" if self.request.method == "POST" else "cancelar"
        return _permissao_usuarios(operacao)

    def post(self, request: Request) -> Response:
        """Ativa ou desativa um vínculo preservando o registro histórico."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = OperacaoVinculoSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        vinculo = serializer.validated_data["vinculo"]
        acao = serializer.validated_data["acao"]
        vinculo.estado = (
            VinculoOrganizacao.Estado.ATIVO
            if acao == "ativar"
            else VinculoOrganizacao.Estado.INATIVO
        )
        vinculo.save(update_fields=["estado", "atualizado_em"])
        return Response({"vinculo_id": vinculo.pk, "estado": vinculo.estado})

    def delete(self, request: Request) -> Response:
        """Remove logicamente o vínculo sem apagar o registro."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = VinculoAlvoSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        vinculo = serializer.validated_data["vinculo"]
        if vinculo.estado != VinculoOrganizacao.Estado.REMOVIDO:
            vinculo.estado = VinculoOrganizacao.Estado.REMOVIDO
            vinculo.save(update_fields=["estado", "atualizado_em"])
        return Response({"vinculo_id": vinculo.pk, "estado": vinculo.estado})


class AdminPerfisView(APIView):
    """Criação de perfis personalizados da organização."""

    def get_permissions(self) -> list[BasePermission]:
        return _permissao_usuarios("cadastrar")

    def post(self, request: Request) -> Response:
        """Cria perfil personalizado usando somente permissões do catálogo."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = PerfilPersonalizadoAdminSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        perfil = serializer.save()
        return Response(
            {
                "perfil_id": perfil.pk,
                "nome": perfil.nome,
                "permissoes": sorted(perfil.codigos_permissoes()),
            },
            status=status.HTTP_201_CREATED,
        )


class AdminPermissoesIndividuaisView(APIView):
    """Concessão e remoção de exceções individuais de permissão."""

    def get_permissions(self) -> list[BasePermission]:
        return _permissao_usuarios("editar")

    def post(self, request: Request) -> Response:
        """Concede permissão individual adicional ou restritiva."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = ConcessaoPermissaoIndividualSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        concessao = serializer.save()
        return Response(
            {
                "permissao_individual_id": concessao.pk,
                "vinculo_id": concessao.vinculo_id,
                "tipo": concessao.tipo,
            },
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request: Request) -> Response:
        """Remove a exceção individual informada."""
        organizacao = _organizacao_da_requisicao(request)
        serializer = RemocaoPermissaoIndividualSerializer(
            data=request.data,
            context={"organizacao": organizacao},
        )
        serializer.is_valid(raise_exception=True)
        concessao = serializer.validated_data["concessao"]
        concessao.delete()
        return Response({"removida": True})
