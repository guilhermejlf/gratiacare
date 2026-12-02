"""Provedor de pagamento configurável por PROVEDOR_PAGAMENTO, simulado por padrão."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
from functools import cache
from uuid import uuid4

from django.conf import settings
from django.utils.module_loading import import_string

PROVEDOR_PADRAO = "apps.comum.integracoes.pagamento.PagamentoSimulado"


@dataclass
class Cobranca:
    assinatura_id: int
    valor: Decimal
    id_externo: str


class ProvedorPagamento(ABC):
    @abstractmethod
    def cobrar(self, assinatura_id: int, valor: Decimal) -> Cobranca:
        """Solicita uma cobrança ao provedor."""


@dataclass
class PagamentoSimulado(ProvedorPagamento):
    cobrancas: list[Cobranca] = field(default_factory=list)

    def cobrar(self, assinatura_id: int, valor: Decimal) -> Cobranca:
        cobranca = Cobranca(assinatura_id, valor, str(uuid4()))
        self.cobrancas.append(cobranca)
        return cobranca


@cache
def _instanciar(caminho: str) -> ProvedorPagamento:
    return import_string(caminho)()


def obter_provedor_pagamento() -> ProvedorPagamento:
    return _instanciar(getattr(settings, "PROVEDOR_PAGAMENTO", PROVEDOR_PADRAO))
