"""Ponto de entrada de models do app `organizacoes`.

O Django só cria content types (post_migrate de `contenttypes`) para apps
cujo `models_module` existe. Como os models vivem em `modelos*.py`, este
módulo os reexporta explicitamente para que `app_config.models_module`
seja verdadeiro.
"""

from apps.organizacoes.modelos import (
    CompartilhamentoModulo,
    ContatoOrganizacao,
    Organizacao,
    PermissaoUnidade,
    Unidade,
)
from apps.organizacoes.modelos_pagamento import Pagamento, WebhookRecebido
from apps.organizacoes.modelos_planos import (
    Assinatura,
    HistoricoAssinatura,
    ItemAssinatura,
    Plano,
    Recurso,
    RecursoDePlano,
)
from apps.organizacoes.modelos_uso import RegistroUso

__all__ = [
    "Assinatura",
    "CompartilhamentoModulo",
    "ContatoOrganizacao",
    "HistoricoAssinatura",
    "ItemAssinatura",
    "Organizacao",
    "Pagamento",
    "PermissaoUnidade",
    "Plano",
    "Recurso",
    "RecursoDePlano",
    "RegistroUso",
    "Unidade",
    "WebhookRecebido",
]
