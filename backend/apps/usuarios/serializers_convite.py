"""Serializers do fluxo de aceite de convite.

Decisões LGPD documentadas:

- O GET do convite expõe apenas o nome da organização e o e-mail
  **mascarado** do contato (ex.: ``r***@example.com``). O link do convite
  pode ser encaminhado ou aberto em dispositivo compartilhado, então o
  e-mail completo não é necessário para a tela de aceite — o convidado
  sabe qual é o seu e-mail. Nenhum documento (CPF/CNPJ) ou dado interno
  é exposto.
- O payload de aceite não aceita e-mail: o e-mail da conta é sempre o do
  contato convidado, não alterável no aceite (o campo sequer existe no
  serializer, e chaves desconhecidas são ignoradas pelo DRF).
"""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers


def mascarar_email(email: str) -> str:
    """Mascara o e-mail mantendo apenas a inicial da parte local e o domínio."""
    local, _, dominio = email.partition("@")
    inicial = local[0] if local else "*"
    return f"{inicial}***@{dominio}"


class AceiteConviteSerializer(serializers.Serializer):
    """Payload do aceite de convite: nome, senha e confirmação.

    A senha passa pelos validadores configurados em
    ``AUTH_PASSWORD_VALIDATORS`` (tamanho mínimo, senhas comuns, não
    numérica, similaridade com atributos do usuário).
    """

    # O nome é persistido em `first_name` do AbstractUser (limite de 150
    # caracteres); validar o mesmo teto aqui evita DataError/500 no aceite.
    nome = serializers.CharField(max_length=150, trim_whitespace=True)
    senha = serializers.CharField(write_only=True)
    confirmacao_senha = serializers.CharField(write_only=True)

    def validate_senha(self, valor: str) -> str:
        """Aplica os validadores de senha do Django (mínimo razoável)."""
        validate_password(valor)
        return valor

    def validate(self, dados: dict) -> dict:
        """Confirmação precisa ser idêntica à senha."""
        if dados["senha"] != dados["confirmacao_senha"]:
            raise serializers.ValidationError(
                {"confirmacao_senha": "A confirmação de senha não confere."}
            )
        return dados
