"""Dados iniciais de planos e recursos (ORG-014, ORG-034).

Carga idempotente: ``carregar_dados_iniciais()`` pode ser chamada em
migrations, comandos de seed ou shell sem criar duplicatas.
"""

from decimal import Decimal
from typing import Any

from apps.organizacoes.modelos_planos import Plano, Recurso

RECURSOS_INICIAIS: list[tuple[str, str]] = [
    ("agenda", "Agenda de atendimentos"),
    ("pacientes", "Cadastro de pacientes"),
    ("whatsapp", "Notificações por WhatsApp"),
    ("relatorios", "Relatórios gerenciais"),
]

PLANOS_INICIAIS: list[dict[str, Any]] = [
    {
        "nome": "Essencial",
        "preco_base": Decimal("199.00"),
        "unidades_incluidas": 1,
        "preco_unidade_extra": Decimal("99.00"),
        "limite_unidades": 3,
        "limite_profissionais": 5,
        "limite_usuarios": 10,
        "dias_teste": 14,
        "recursos": ["agenda", "pacientes"],
    },
    {
        "nome": "Profissional",
        "preco_base": Decimal("399.00"),
        "unidades_incluidas": 1,
        "preco_unidade_extra": Decimal("149.00"),
        "limite_unidades": None,
        "limite_profissionais": 20,
        "limite_usuarios": 50,
        "dias_teste": 14,
        "recursos": ["agenda", "pacientes", "whatsapp", "relatorios"],
    },
]


def carregar_dados_iniciais() -> list[Plano]:
    """Cria recursos e planos iniciais; alterações posteriores são via dados."""
    recursos = {
        codigo: Recurso.objects.get_or_create(codigo=codigo, defaults={"descricao": desc})[0]
        for codigo, desc in RECURSOS_INICIAIS
    }
    planos = []
    for dados in PLANOS_INICIAIS:
        dados = dict(dados)
        codigos = dados.pop("recursos")
        plano, _ = Plano.objects.get_or_create(nome=dados.pop("nome"), defaults=dados)
        for codigo in codigos:
            plano.vinculos_recursos.get_or_create(
                recurso=recursos[codigo], defaults={"habilitado": True}
            )
        planos.append(plano)
    return planos
