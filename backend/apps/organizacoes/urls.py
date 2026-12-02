"""Rotas do app de organizações."""

from django.urls import path

from apps.organizacoes.views import cadastro_administrativo, cadastro_publico
from apps.organizacoes.views_webhook import receber_pagamento

urlpatterns = [
    path("webhooks/pagamento/", receber_pagamento, name="webhook-pagamento"),
    path(
        "organizacoes/cadastro-publico/",
        cadastro_publico,
        name="organizacao-cadastro-publico",
    ),
    path(
        "organizacoes/admin/",
        cadastro_administrativo,
        name="organizacao-cadastro-administrativo",
    ),
]
