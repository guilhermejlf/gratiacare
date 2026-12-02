"""Acompanhamento da utilização contratada, sem dados pessoais."""

from django.db import models
from django.utils import timezone

from apps.comum.modelos import ModeloTenant


class RegistroUso(ModeloTenant):
    """Retrato da quantidade utilizada após cada inclusão autorizada."""

    class Recurso(models.TextChoices):
        UNIDADE = "unidade", "Unidade"
        PROFISSIONAL = "profissional", "Profissional"
        USUARIO = "usuario", "Usuário"

    recurso = models.CharField(max_length=20, choices=Recurso.choices)
    quantidade = models.PositiveIntegerField()
    quando = models.DateTimeField(default=timezone.now, editable=False)
    alerta = models.BooleanField(default=False)

    class Meta:
        db_table = "usage_records"
        ordering = ["quando", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(recurso__in=["unidade", "profissional", "usuario"]),
                name="uso_recurso_valido",
            )
        ]
