"""Modelos abstratos compartilhados entre os apps do sistema."""

import os

from django.db import models

MODELO_ORGANIZACAO = os.environ.get("TENANT_MODEL", "organizacoes.Organizacao")


class ModeloTenant(models.Model):
    """Base de todo model com isolamento por organização (tenant)."""

    organizacao = models.ForeignKey(
        MODELO_ORGANIZACAO,
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name="organização",
    )

    class Meta:
        abstract = True
