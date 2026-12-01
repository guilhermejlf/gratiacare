"""Modelos do app de organizações contratantes."""

import uuid

from django.core.exceptions import ValidationError
from django.db import models

from apps.comum.modelos import ModeloTenant
from apps.organizacoes.validadores import cnpj_valido, cpf_valido, normalizar_documento


class Organizacao(models.Model):
    """Organização contratante da plataforma (clínica ou profissional autônomo)."""

    class NaturezaContratual(models.TextChoices):
        AUTONOMO = "autonomo", "Profissional autônomo"
        JURIDICA = "juridica", "Pessoa jurídica"

    class Estado(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        INATIVA = "inativa", "Inativa"

    natureza = models.CharField(
        max_length=20,
        choices=NaturezaContratual.choices,
        default=NaturezaContratual.JURIDICA,
        verbose_name="natureza contratual",
    )
    documento = models.CharField(max_length=14, unique=True, verbose_name="documento")
    nome = models.CharField(max_length=200, verbose_name="nome")
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.ATIVA,
        verbose_name="estado",
    )

    class Meta:
        db_table = "organizations"
        verbose_name = "organização"
        verbose_name_plural = "organizações"

    def __str__(self) -> str:
        return self.nome

    def clean_fields(self, exclude=None) -> None:
        if not exclude or "documento" not in exclude:
            self.documento = normalizar_documento(self.documento)
        super().clean_fields(exclude=exclude)

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)

    def clean(self) -> None:
        super().clean()
        if self.natureza == self.NaturezaContratual.AUTONOMO:
            if not cpf_valido(self.documento):
                raise ValidationError({"documento": "CPF inválido."})
        elif not cnpj_valido(self.documento):
            raise ValidationError({"documento": "CNPJ inválido."})
        self.documento = normalizar_documento(self.documento)


class Unidade(ModeloTenant):
    """Unidade (clínica/consultório) pertencente a uma organização."""

    nome = models.CharField(max_length=200, verbose_name="nome")

    class Meta:
        db_table = "clinic_units"
        verbose_name = "unidade"
        verbose_name_plural = "unidades"

    def __str__(self) -> str:
        return self.nome


class ContatoOrganizacao(ModeloTenant):
    """Responsável inicial pela organização, sem dados sensíveis desnecessários."""

    class Estado(models.TextChoices):
        PENDENTE_VALIDACAO = "pendente_validacao", "Pendente de validação"
        VALIDADO = "validado", "Validado"

    nome = models.CharField(max_length=200, verbose_name="nome")
    email = models.EmailField(verbose_name="e-mail")
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDENTE_VALIDACAO,
        verbose_name="estado",
    )
    token_convite = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="token do convite",
    )

    class Meta:
        db_table = "organization_contacts"
        verbose_name = "contato da organização"
        verbose_name_plural = "contatos das organizações"

    def __str__(self) -> str:
        return self.nome
