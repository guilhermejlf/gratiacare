"""Contexto da organização (tenant) ativa na execução atual."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

_organizacao_atual: ContextVar[Any] = ContextVar("organizacao_atual", default=None)


def definir_organizacao(organizacao: Any) -> None:
    """Define a organização ativa no contexto atual."""
    _organizacao_atual.set(organizacao)


def obter_organizacao() -> Any:
    """Retorna a organização ativa no contexto atual, ou None."""
    return _organizacao_atual.get()


def limpar_organizacao() -> None:
    """Remove a organização ativa do contexto atual."""
    _organizacao_atual.set(None)


@contextmanager
def usar_organizacao(organizacao: Any) -> Iterator[None]:
    """Define a organização ativa apenas dentro do bloco `with`."""
    token = _organizacao_atual.set(organizacao)
    try:
        yield
    finally:
        _organizacao_atual.reset(token)
