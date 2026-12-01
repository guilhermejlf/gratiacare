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

    class Estrutura(models.TextChoices):
        CENTRALIZADA = "centralizada", "Centralizada"
        INDEPENDENTE = "independente", "Independente"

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
    estrutura = models.CharField(
        max_length=20,
        choices=Estrutura.choices,
        default=Estrutura.CENTRALIZADA,
        verbose_name="estrutura de contas",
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
    administracao_propria = models.BooleanField(
        default=False,
        verbose_name="administração própria",
    )
    credenciais_proprias = models.BooleanField(
        default=False,
        verbose_name="credenciais próprias",
    )

    class Meta:
        db_table = "clinic_units"
        verbose_name = "unidade"
        verbose_name_plural = "unidades"

    def __str__(self) -> str:
        return self.nome


class PermissaoUnidade(ModeloTenant):
    """Permissão atribuída a uma unidade dentro da organização.

    Na estrutura centralizada, a organização gerencia administração e
    vínculos, respeitando as permissões registradas por unidade (ORG-011).
    """

    unidade = models.ForeignKey(
        Unidade,
        on_delete=models.CASCADE,
        related_name="permissoes",
        verbose_name="unidade",
    )
    permissao = models.CharField(max_length=100, verbose_name="permissão")

    class Meta:
        db_table = "unit_permissions"
        verbose_name = "permissão de unidade"
        verbose_name_plural = "permissões de unidades"
        constraints = [
            models.UniqueConstraint(
                fields=["organizacao", "unidade", "permissao"],
                name="permissao_unidade_unica",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.unidade}: {self.permissao}"

    def clean(self) -> None:
        super().clean()
        if self.unidade_id and self.unidade.organizacao_id != self.organizacao_id:
            raise ValidationError({"unidade": "A unidade deve pertencer à mesma organização."})


class CompartilhamentoModulo(ModeloTenant):
    """Configuração por módulo do que pode ser compartilhado entre unidades.

    Um registro por módulo e organização marca se os dados daquele módulo
    são compartilháveis entre as unidades da organização (ORG-013).
    """

    modulo = models.CharField(max_length=100, verbose_name="módulo")
    compartilhavel = models.BooleanField(
        default=False,
        verbose_name="compartilhável entre unidades",
    )

    class Meta:
        db_table = "module_sharing"
        verbose_name = "compartilhamento de módulo"
        verbose_name_plural = "compartilhamentos de módulos"
        constraints = [
            models.UniqueConstraint(
                fields=["organizacao", "modulo"],
                name="compartilhamento_modulo_unico",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.modulo} ({'compartilhável' if self.compartilhavel else 'restrito'})"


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
