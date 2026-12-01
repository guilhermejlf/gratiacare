"""Modelos abstratos compartilhados entre os apps do sistema."""

import os
from copy import deepcopy

from django.db import models
from django.db.models.base import ModelBase

MODELO_ORGANIZACAO = os.environ.get("TENANT_MODEL", "organizacoes.Organizacao")


class MetaModeloTenant(ModelBase):
    """Alinha a FK `organizacao` de cada subclasse concreta ao TENANT_MODEL atual."""

    def __new__(mcls, nome, bases, atributos, **kwargs):
        if "organizacao" not in atributos:
            for base in bases:
                if isinstance(base, ModelBase) and base._meta.abstract:
                    campo = deepcopy(base._meta.get_field("organizacao"))
                    campo.remote_field.model = os.environ.get(
                        "TENANT_MODEL", "organizacoes.Organizacao"
                    )
                    atributos["organizacao"] = campo
                    break
        return super().__new__(mcls, nome, bases, atributos, **kwargs)


class ModeloTenant(models.Model, metaclass=MetaModeloTenant):
    """Base de todo model com isolamento por organização (tenant)."""

    organizacao = models.ForeignKey(
        MODELO_ORGANIZACAO,
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name="organização",
    )

    class Meta:
        abstract = True
