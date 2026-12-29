"""Modelos e operações de sessões de usuário e registros de acesso."""

from typing import TYPE_CHECKING, Any

from django.conf import settings
from django.db import models
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed

if TYPE_CHECKING:
    from rest_framework.request import Request

    from apps.usuarios.modelos import Usuario


class SessaoUsuario(models.Model):
    """Sessão autenticada associada ao token DRF emitido no login.

    O projeto usa o token padrão do DRF como credencial. Encerrar a sessão
    invalida essa credencial removendo o token correspondente; a linha da
    sessão permanece para rastreabilidade, conforme USR-028/029.
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sessoes",
        verbose_name="usuário",
    )
    token = models.ForeignKey(
        "authtoken.Token",
        on_delete=models.SET_NULL,
        related_name="sessoes_usuario",
        null=True,
        blank=True,
        verbose_name="token",
    )
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="criado em")
    encerrada_em = models.DateTimeField(null=True, blank=True, verbose_name="encerrada em")
    endereco_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name="endereço IP")
    agente_usuario = models.CharField(max_length=255, blank=True, verbose_name="agente de usuário")

    class Meta:
        db_table = "user_sessions"
        verbose_name = "sessão de usuário"
        verbose_name_plural = "sessões de usuários"
        indexes = [
            models.Index(fields=["usuario", "encerrada_em"], name="sessao_usuario_ativa_idx"),
            models.Index(fields=["criado_em"], name="sessao_criado_em_idx"),
        ]

    @property
    def ativa(self) -> bool:
        """Indica se a sessão ainda não foi encerrada."""
        return self.encerrada_em is None

    def __str__(self) -> str:
        return f"Sessão {self.pk} de {self.usuario_id}"


EVENTO_LOGIN = "login"
EVENTO_LOGOUT = "logout"
EVENTO_SESSAO_ENCERRADA = "sessao_encerrada"


class RegistroAcesso(models.Model):
    """Registro auditável de acesso, sem senha nem conteúdo de requisição."""

    class Evento(models.TextChoices):
        LOGIN = EVENTO_LOGIN, "Login"
        LOGOUT = EVENTO_LOGOUT, "Logout"
        SESSAO_ENCERRADA = EVENTO_SESSAO_ENCERRADA, "Sessão encerrada"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="registros_acesso",
        verbose_name="usuário",
    )
    sessao = models.ForeignKey(
        SessaoUsuario,
        on_delete=models.PROTECT,
        related_name="registros_acesso",
        null=True,
        blank=True,
        verbose_name="sessão",
    )
    evento = models.CharField(max_length=30, choices=Evento.choices, verbose_name="evento")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="criado em")
    endereco_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name="endereço IP")
    agente_usuario = models.CharField(max_length=255, blank=True, verbose_name="agente de usuário")

    class Meta:
        db_table = "user_access_logs"
        verbose_name = "registro de acesso"
        verbose_name_plural = "registros de acesso"
        indexes = [
            models.Index(fields=["usuario", "criado_em"], name="acesso_usuario_data_idx"),
            models.Index(fields=["evento", "criado_em"], name="acesso_evento_data_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.evento} de {self.usuario_id} em {self.criado_em}"


class AutenticacaoTokenSessao(TokenAuthentication):
    """Autenticação por token que rejeita tokens de sessões encerradas.

    Estende `TokenAuthentication` sem alterar o formato da credencial. Tokens
    legados criados diretamente em testes/integrações e ainda sem sessão
    continuam seguindo a validação padrão; quando há sessão encerrada vinculada,
    a credencial é recusada mesmo que a linha do token ainda exista.
    """

    def authenticate_credentials(self, key: str):
        usuario_e_token = super().authenticate_credentials(key)
        token = usuario_e_token[1]
        if SessaoUsuario.objects.filter(token=token, encerrada_em__isnull=False).exists():
            raise AuthenticationFailed("Sessão encerrada.")
        return usuario_e_token


def identificacao_requisicao(request: "Request | None") -> dict[str, Any]:
    """Extrai apenas IP e agente de usuário, nunca corpo ou credenciais."""
    if request is None:
        return {"endereco_ip": None, "agente_usuario": ""}
    return {
        "endereco_ip": request.META.get("REMOTE_ADDR") or None,
        "agente_usuario": str(request.META.get("HTTP_USER_AGENT", ""))[:255],
    }


def registrar_acesso(
    *,
    usuario: "Usuario",
    evento: str,
    sessao: SessaoUsuario | None = None,
    request: "Request | None" = None,
) -> RegistroAcesso:
    """Cria registro de acesso contendo somente dados necessários à segurança."""
    return RegistroAcesso.objects.create(
        usuario=usuario,
        sessao=sessao,
        evento=evento,
        **identificacao_requisicao(request),
    )


def encerrar_sessao(
    sessao: SessaoUsuario,
    *,
    request: "Request | None" = None,
    evento: str = EVENTO_SESSAO_ENCERRADA,
    invalidar_token: bool = True,
) -> bool:
    """Encerra a sessão e, por padrão, invalida o token associado.

    Retorna `False` quando a sessão já estava encerrada, mantendo a operação
    idempotente. A remoção do token é a integração com a autenticação DRF: o
    `TokenAuthentication` passa a rejeitar a credencial porque ela não existe.
    """
    if sessao.encerrada_em is not None:
        return False
    token = sessao.token
    sessao.encerrada_em = timezone.now()
    sessao.save(update_fields=["encerrada_em"])
    registrar_acesso(
        usuario=sessao.usuario,
        sessao=sessao,
        evento=evento,
        request=request,
    )
    if invalidar_token and token is not None:
        token.delete()
    return True


def encerrar_sessoes_ativas_usuario(
    usuario: "Usuario",
    *,
    request: "Request | None" = None,
) -> int:
    """Encerra todas as sessões ativas de um usuário, preservando o histórico."""
    sessoes = list(
        SessaoUsuario.objects.filter(usuario=usuario, encerrada_em__isnull=True).select_related(
            "token"
        )
    )
    for sessao in sessoes:
        encerrar_sessao(sessao, request=request)
    return len(sessoes)
