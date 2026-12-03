"""Dados iniciais do catálogo de permissões e perfis predefinidos.

Carga idempotente: ``carregar_dados_iniciais()`` pode ser chamada em
migrations, comandos de seed ou shell sem criar duplicatas.

Escolhas dos conjuntos iniciais (documentadas, USR-011/017/019):

- **Proprietário**: gestão total administrativa/financeira da
  organização — todas as operações dos módulos administrativos, exceto
  `plataforma.administrar` (administração SaaS não pertence à
  organização) e exceto **todo o módulo de prontuário**: ser dono da
  organização não concede acesso clínico (USR-017/023/027 — profissão e
  propriedade não são permissão). Acesso clínico só vem de perfil
  clínico (ex.: Médico) ou de concessão individual explícita (USR-014).
- **Administrador**: gestão completa de organização, usuários e recepção,
  relatórios, e financeiro apenas em leitura/exportação — sem receber,
  estornar ou fechar caixa (financeiro irrestrito fica com o perfil
  Financeiro ou com concessão individual). Sem prontuário.
- **Médico**: prontuário completo (visualizar, cadastrar, editar) e
  recepção em leitura (agenda/pacientes). Sem financeiro.
- **Recepcionista**: recepção completa, inclusive cancelar atendimentos;
  nenhuma operação financeira (USR-019) — recebimentos eventuais ocorrem
  por permissão individual adicional (USR-014). Sem prontuário.
- **Financeiro**: módulo financeiro completo e recepção em leitura;
  nenhuma operação de prontuário (USR-017 — dado clínico restrito a
  perfis clínicos).
- **Administrador SaaS**: `plataforma.administrar` e leitura de
  organizações/usuários — atuação no nível da plataforma.
"""

from typing import Any

from apps.usuarios.modelos_permissoes import (
    OPERACOES_POR_MODULO,
    RESTRICOES_OBRIGATORIAS,
    Perfil,
    Permissao,
)

DESCRICOES_OPERACOES: dict[str, str] = {
    "visualizar": "Visualizar registros",
    "cadastrar": "Cadastrar registros",
    "editar": "Editar registros",
    "cancelar": "Cancelar registros",
    "receber": "Receber pagamentos",
    "estornar": "Estornar recebimentos",
    "fechar_caixa": "Fechar caixa",
    "exportar": "Exportar dados",
    "administrar": "Administrar a plataforma",
}


def catalogo_inicial() -> list[dict[str, Any]]:
    """Entradas do catálogo derivadas de OPERACOES_POR_MODULO."""
    entradas = []
    for modulo, operacoes in OPERACOES_POR_MODULO.items():
        for operacao in operacoes:
            codigo = f"{modulo}.{operacao}"
            entradas.append(
                {
                    "codigo": codigo,
                    "descricao": f"{DESCRICOES_OPERACOES[operacao]} no módulo {modulo}",
                    "restricao_obrigatoria": codigo in RESTRICOES_OBRIGATORIAS,
                }
            )
    return entradas


def _codigos(modulo: str, operacoes: list[str]) -> list[str]:
    return [f"{modulo}.{operacao}" for operacao in operacoes]


PERFIS_PREDEFINIDOS: list[dict[str, Any]] = [
    {
        "nome": "Proprietário",
        "permissoes": [
            codigo
            for codigo_modulo in [
                _codigos(modulo, operacoes)
                for modulo, operacoes in OPERACOES_POR_MODULO.items()
                if modulo not in ("plataforma", "prontuario")
            ]
            for codigo in codigo_modulo
        ],
    },
    {
        "nome": "Administrador",
        "permissoes": (
            _codigos("organizacoes", ["visualizar", "cadastrar", "editar"])
            + _codigos("usuarios", ["visualizar", "cadastrar", "editar", "cancelar"])
            + _codigos("recepcao", ["visualizar", "cadastrar", "editar", "cancelar"])
            + _codigos("relatorios", ["visualizar", "exportar"])
            + _codigos("financeiro", ["visualizar", "exportar"])
        ),
    },
    {
        "nome": "Médico",
        "permissoes": (
            _codigos("prontuario", ["visualizar", "cadastrar", "editar"])
            + _codigos("recepcao", ["visualizar"])
        ),
    },
    {
        "nome": "Recepcionista",
        "permissoes": (
            _codigos("recepcao", ["visualizar", "cadastrar", "editar", "cancelar"])
            + _codigos("organizacoes", ["visualizar"])
        ),
    },
    {
        "nome": "Financeiro",
        "permissoes": (
            _codigos(
                "financeiro",
                [
                    "visualizar",
                    "cadastrar",
                    "editar",
                    "cancelar",
                    "receber",
                    "estornar",
                    "fechar_caixa",
                    "exportar",
                ],
            )
            + _codigos("recepcao", ["visualizar"])
            + _codigos("relatorios", ["visualizar", "exportar"])
        ),
    },
    {
        "nome": "Administrador SaaS",
        "permissoes": (
            _codigos("plataforma", ["administrar"])
            + _codigos("organizacoes", ["visualizar"])
            + _codigos("usuarios", ["visualizar"])
        ),
    },
]


def carregar_dados_iniciais() -> list[Perfil]:
    """Cria catálogo de permissões e perfis predefinidos; idempotente."""
    permissoes = {}
    for entrada in catalogo_inicial():
        permissoes[entrada["codigo"]] = Permissao.objects.get_or_create(
            codigo=entrada["codigo"],
            defaults={
                "descricao": entrada["descricao"],
                "restricao_obrigatoria": entrada["restricao_obrigatoria"],
            },
        )[0]
    perfis = []
    for dados in PERFIS_PREDEFINIDOS:
        perfil, _ = Perfil.objects.get_or_create(
            nome=dados["nome"],
            organizacao=None,
            defaults={"tipo": Perfil.Tipo.PREDEFINIDO, "ativo": True},
        )
        for codigo in dados["permissoes"]:
            perfil.vinculos_permissoes.get_or_create(permissao=permissoes[codigo])
        perfis.append(perfil)
    return perfis
