"""Serializers das sessões do próprio usuário."""

from typing import Any

from rest_framework import serializers

from apps.usuarios.modelos_sessoes import SessaoUsuario


class SessaoUsuarioSerializer(serializers.ModelSerializer):
    """Representação segura de uma sessão, sem token nem credenciais."""

    ativa = serializers.BooleanField(read_only=True)
    atual = serializers.SerializerMethodField()

    class Meta:
        model = SessaoUsuario
        fields = (
            "id",
            "criado_em",
            "encerrada_em",
            "ativa",
            "atual",
            "endereco_ip",
            "agente_usuario",
        )
        read_only_fields = fields

    def get_atual(self, sessao: SessaoUsuario) -> bool:
        """Informa se a sessão corresponde ao token usado na requisição."""
        request = self.context.get("request")
        token: Any = getattr(request, "auth", None)
        return bool(token is not None and sessao.token_id == getattr(token, "pk", None))
