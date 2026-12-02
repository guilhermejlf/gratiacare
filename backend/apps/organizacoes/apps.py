from django.apps import AppConfig


class OrganizacoesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.organizacoes"
    label = "organizacoes"
    verbose_name = "Organizações"

    def ready(self) -> None:
        from apps.organizacoes import modelos, modelos_pagamento, modelos_planos  # noqa: F401
