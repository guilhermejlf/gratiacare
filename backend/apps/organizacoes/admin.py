"""Administração de organizações, planos, recursos e limites (ORG-034)."""

from django.contrib import admin

from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao, Unidade
from apps.organizacoes.modelos_planos import (
    Assinatura,
    Plano,
    Recurso,
    RecursoDePlano,
)


class RecursoDePlanoInline(admin.TabularInline):
    model = RecursoDePlano
    extra = 1


@admin.register(Organizacao)
class OrganizacaoAdmin(admin.ModelAdmin):
    list_display = ("nome", "documento", "natureza", "estado")


@admin.register(Unidade)
class UnidadeAdmin(admin.ModelAdmin):
    list_display = ("nome", "organizacao")


@admin.register(ContatoOrganizacao)
class ContatoOrganizacaoAdmin(admin.ModelAdmin):
    list_display = ("nome", "email", "estado", "organizacao")


@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descricao")


@admin.register(Plano)
class PlanoAdmin(admin.ModelAdmin):
    list_display = (
        "nome",
        "preco_base",
        "unidades_incluidas",
        "preco_unidade_extra",
        "limite_unidades",
        "limite_profissionais",
        "limite_usuarios",
        "dias_teste",
    )
    inlines = [RecursoDePlanoInline]


@admin.register(Assinatura)
class AssinaturaAdmin(admin.ModelAdmin):
    list_display = ("organizacao", "plano", "estado", "inicio", "fim_teste")
