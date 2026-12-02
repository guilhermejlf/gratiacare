"""Serializers da API de autenticação."""

from rest_framework import serializers

from apps.usuarios.modelos import Usuario


class LoginSerializer(serializers.Serializer):
    """Payload do login: e-mail e senha."""

    email = serializers.EmailField()
    senha = serializers.CharField(write_only=True)


class UsuarioSessaoSerializer(serializers.ModelSerializer):
    """Dados mínimos do usuário autenticado (LGPD: só o necessário)."""

    nome = serializers.SerializerMethodField()

    class Meta:
        model = Usuario
        fields = ("id", "email", "nome")

    def get_nome(self, usuario: Usuario) -> str:
        """Nome de exibição: nome completo ou o username como fallback."""
        return usuario.get_full_name() or usuario.username
