"""Views para consulta e encerramento das sessões do próprio usuário."""

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.usuarios.modelos_sessoes import SessaoUsuario, encerrar_sessao
from apps.usuarios.serializers_sessoes import SessaoUsuarioSerializer


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def listar_sessoes(request: Request) -> Response:
    """Lista somente as sessões do usuário autenticado."""
    sessoes = SessaoUsuario.objects.filter(usuario=request.user).order_by("-criado_em", "-id")
    serializer = SessaoUsuarioSerializer(sessoes, many=True, context={"request": request})
    return Response(serializer.data)


@api_view(["POST", "DELETE"])
@permission_classes([IsAuthenticated])
def encerrar_sessao_especifica(request: Request, sessao_id: int) -> Response:
    """Encerra uma sessão específica do próprio usuário.

    Sessões de outros usuários recebem 404 para não revelar existência. Ao
    encerrar, o token vinculado é apagado; por isso a autenticação padrão por
    token do DRF passa a negar requisições subsequentes com aquela credencial.
    """
    sessao = get_object_or_404(SessaoUsuario, pk=sessao_id, usuario=request.user)
    encerrar_sessao(sessao, request=request)
    return Response(status=status.HTTP_204_NO_CONTENT)
