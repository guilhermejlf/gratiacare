"""Rotas do app de organizações."""

from django.urls import path

from apps.organizacoes.views import cadastro_administrativo, cadastro_publico

urlpatterns = [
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
