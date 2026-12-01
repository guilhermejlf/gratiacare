"""Interface de notificação com implementação simulada para testes.

O canal concreto é configurável pela setting ``CANAL_NOTIFICACAO``
(caminho de importação da classe). Até a definição de um provedor real,
a implementação padrão registra os envios em memória para verificação.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from functools import cache

from django.conf import settings
from django.utils.module_loading import import_string

CANAL_PADRAO = "apps.comum.integracoes.notificacao.NotificacaoSimulada"


@dataclass
class MensagemEnviada:
    """Registro de uma notificação disparada."""

    destinatario: str
    assunto: str
    conteudo: str


class CanalNotificacao(ABC):
    """Interface do canal de notificação usado pelos serviços de domínio."""

    @abstractmethod
    def enviar(self, destinatario: str, assunto: str, conteudo: str) -> None:
        """Dispara uma mensagem ao destinatário."""


@dataclass
class NotificacaoSimulada(CanalNotificacao):
    """Implementação simulada: nunca usa canal real, só registra os envios."""

    envios: list[MensagemEnviada] = field(default_factory=list)

    def enviar(self, destinatario: str, assunto: str, conteudo: str) -> None:
        self.envios.append(
            MensagemEnviada(destinatario=destinatario, assunto=assunto, conteudo=conteudo)
        )


@cache
def _instanciar(caminho: str) -> CanalNotificacao:
    return import_string(caminho)()


def obter_canal_notificacao() -> CanalNotificacao:
    """Retorna a implementação configurada em ``CANAL_NOTIFICACAO``."""
    caminho = getattr(settings, "CANAL_NOTIFICACAO", CANAL_PADRAO)
    return _instanciar(caminho)
