"""Views da API de autenticação por token."""

from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.usuarios.modelos_sessoes import (
    EVENTO_LOGIN,
    EVENTO_LOGOUT,
    SessaoUsuario,
    encerrar_sessao,
    identificacao_requisicao,
    registrar_acesso,
)
from apps.usuarios.serializers import LoginSerializer, UsuarioSessaoSerializer

_RESPOSTA_CREDENCIAIS_INVALIDAS = Response(
    {"detalhe": "Credenciais inválidas."},
    status=status.HTTP_400_BAD_REQUEST,
)


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request: Request) -> Response:
    """Autentica por e-mail e senha e emite um token de acesso.

    Credenciais inválidas retornam 400 com mensagem genérica, sem
    revelar qual campo falhou nem se o usuário existe.
    """
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    usuario = authenticate(
        request,
        username=serializer.validated_data["email"],
        password=serializer.validated_data["senha"],
    )
    if usuario is None:
        return _RESPOSTA_CREDENCIAIS_INVALIDAS
    with transaction.atomic():
        token, _ = Token.objects.get_or_create(user=usuario)
        sessao = SessaoUsuario.objects.create(
            usuario=usuario,
            token=token,
            **identificacao_requisicao(request),
        )
        registrar_acesso(
            usuario=usuario,
            sessao=sessao,
            evento=EVENTO_LOGIN,
            request=request,
        )
    return Response({"token": token.key})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request: Request) -> Response:
    """Encerra a sessão e invalida o token usado na requisição."""
    token = request.auth
    if isinstance(token, Token):
        with transaction.atomic():
            sessoes = list(
                SessaoUsuario.objects.filter(token=token, encerrada_em__isnull=True).select_related(
                    "token", "usuario"
                )
            )
            if sessoes:
                for sessao in sessoes:
                    encerrar_sessao(
                        sessao,
                        request=request,
                        evento=EVENTO_LOGOUT,
                        invalidar_token=False,
                    )
            else:
                registrar_acesso(
                    usuario=request.user,
                    evento=EVENTO_LOGOUT,
                    request=request,
                )
            token.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request: Request) -> Response:
    """Retorna os dados básicos do usuário autenticado."""
    return Response(UsuarioSessaoSerializer(request.user).data)
