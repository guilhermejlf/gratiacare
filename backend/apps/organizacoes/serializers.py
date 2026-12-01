"""Serializers da API de organizações."""

from rest_framework import serializers

from apps.organizacoes.modelos import Organizacao


class CadastroOrganizacaoSerializer(serializers.Serializer):
    """Payload do cadastro de organização (público ou administrativo).

    A validação do documento (CPF/CNPJ conforme a natureza) e a
    rejeição de duplicidade acontecem no serviço de domínio.
    """

    natureza = serializers.ChoiceField(
        choices=Organizacao.NaturezaContratual.choices,
        default=Organizacao.NaturezaContratual.JURIDICA,
        error_messages={"invalid_choice": "Natureza contratual inválida."},
    )
    documento = serializers.CharField(max_length=18)
    nome = serializers.CharField(max_length=200)
    nome_unidade = serializers.CharField(max_length=200)
    nome_responsavel = serializers.CharField(max_length=200)
    email_responsavel = serializers.EmailField()
