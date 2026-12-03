"""Modelos de vínculos de usuários com organizações e unidades."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class VinculoOrganizacao(models.Model):
    """Vínculo independente entre um usuário e uma organização contratante.

    Decisão de desenho: `perfil` é um texto flexível nesta fase porque o model
    `Perfil` só será introduzido na T-03-02. Uma FK lazy para um model ainda
    inexistente deixaria o estado da aplicação inconsistente; na T-03-02 a
    referência poderá ser materializada sem migração destrutiva.

    A remoção é lógica (`Estado.REMOVIDO`) e as FKs usam `PROTECT`, evitando
    cascatas destrutivas e preservando o histórico exigido por USR-010.
    """

    class Estado(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        INATIVO = "inativo", "Inativo"
        REMOVIDO = "removido", "Removido"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="vinculos_organizacionais",
        verbose_name="usuário",
    )
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao",
        on_delete=models.PROTECT,
        related_name="vinculos_usuarios",
        verbose_name="organização",
    )
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.ATIVO,
        verbose_name="estado",
    )
    perfil = models.CharField(max_length=100, blank=True, verbose_name="perfil")
    configuracoes = models.JSONField(default=dict, blank=True, verbose_name="configurações")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="atualizado em")

    class Meta:
        db_table = "organization_memberships"
        verbose_name = "vínculo organizacional"
        verbose_name_plural = "vínculos organizacionais"
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "organizacao"],
                name="vinculo_usuario_organizacao_unico",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.usuario} em {self.organizacao}"


class VinculoUnidade(models.Model):
    """Autorização de um vínculo organizacional para operar em uma unidade."""

    class Estado(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        INATIVO = "inativo", "Inativo"
        REMOVIDO = "removido", "Removido"

    vinculo_organizacional = models.ForeignKey(
        VinculoOrganizacao,
        on_delete=models.PROTECT,
        related_name="vinculos_unidades",
        verbose_name="vínculo organizacional",
    )
    unidade = models.ForeignKey(
        "organizacoes.Unidade",
        on_delete=models.PROTECT,
        related_name="vinculos_usuarios",
        verbose_name="unidade",
    )
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.ATIVO,
        verbose_name="estado",
    )
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="atualizado em")

    class Meta:
        db_table = "unit_memberships"
        verbose_name = "vínculo de unidade"
        verbose_name_plural = "vínculos de unidades"
        constraints = [
            models.UniqueConstraint(
                fields=["vinculo_organizacional", "unidade"],
                name="vinculo_unidade_unico",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.vinculo_organizacional} em {self.unidade}"

    def clean(self) -> None:
        super().clean()
        if (
            self.vinculo_organizacional_id
            and self.unidade_id
            and self.vinculo_organizacional.organizacao_id != self.unidade.organizacao_id
        ):
            raise ValidationError(
                {"unidade": "A unidade deve pertencer à organização do vínculo organizacional."}
            )

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)
