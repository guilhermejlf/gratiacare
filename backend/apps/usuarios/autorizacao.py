"""Motor de autorização por organização, unidade, módulo e operação.

A organização da requisição é determinada nesta fase pela seguinte
precedência:

1. contexto de tenant já definido em ``apps.comum.tenant`` (ContextVar);
2. cabeçalho intermediário ``X-Organizacao-Id`` (ou ``X-Organizacao``);
3. vínculo organizacional ativo único do usuário autenticado.

Se houver mais de um vínculo ativo e nenhum contexto/cabeçalho válido, a
requisição é ambígua e a permissão é negada. A seleção explícita completa
de organização será tratada na T-03-06. A unidade é informada pelo
cabeçalho intermediário ``X-Unidade-Id`` e, quando presente, precisa
pertencer à organização resolvida e possuir vínculo de unidade ativo.
"""

from typing import Any

from django.core.exceptions import ValidationError
from rest_framework.permissions import BasePermission

from apps.comum.tenant import obter_organizacao
from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.modelos_permissoes import permissoes_efetivas
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade

_ATRIBUTO_CACHE = "_cache_autorizacao"


def _cache_requisicao(requisicao: Any) -> dict[Any, Any]:
    """Cache isolado no objeto da requisição, sem compartilhamento entre tenants."""
    cache = getattr(requisicao, _ATRIBUTO_CACHE, None)
    if cache is None:
        cache = {}
        setattr(requisicao, _ATRIBUTO_CACHE, cache)
    return cache


def _buscar_por_id(modelo: Any, valor: Any) -> Any:
    """Converte um identificador em model, retornando None para valor inválido."""
    if valor in (None, ""):
        return None
    if isinstance(valor, modelo):
        return valor
    try:
        return modelo.objects.filter(pk=valor).first()
    except (TypeError, ValueError, ValidationError):
        return None


def _organizacao_de_vinculo_unico(usuario: Any) -> Organizacao | None:
    """Usa a organização do único vínculo ativo; ambiguidade não autoriza."""
    vinculos = list(
        VinculoOrganizacao.objects.filter(
            usuario=usuario,
            estado=VinculoOrganizacao.Estado.ATIVO,
        ).select_related("organizacao")[:2]
    )
    if len(vinculos) != 1:
        return None
    return vinculos[0].organizacao


def resolver_organizacao_requisicao(requisicao: Any) -> Organizacao | None:
    """Resolve a organização da requisição conforme a precedência documentada.

    Um contexto ou cabeçalho explícito inválido não cai no fallback de
    vínculo único: seleção explícita inválida deve negar, nunca ampliar.
    """
    cache = _cache_requisicao(requisicao)
    if "organizacao" in cache:
        return cache["organizacao"]

    organizacao_contexto = obter_organizacao()
    if organizacao_contexto is not None:
        organizacao = _buscar_por_id(Organizacao, organizacao_contexto)
    else:
        identificador = requisicao.headers.get("X-Organizacao-Id") or requisicao.headers.get(
            "X-Organizacao"
        )
        if identificador:
            organizacao = _buscar_por_id(Organizacao, identificador)
        else:
            organizacao = _organizacao_de_vinculo_unico(requisicao.user)

    if organizacao is not None and organizacao.estado != Organizacao.Estado.ATIVA:
        organizacao = None

    cache["organizacao"] = organizacao
    return organizacao


def _resolver_unidade_requisicao(
    requisicao: Any,
    organizacao: Organizacao,
) -> tuple[Unidade | None, bool]:
    """Resolve unidade explícita; retorna também se uma unidade foi exigida."""
    identificador = requisicao.headers.get("X-Unidade-Id")
    if not identificador:
        return None, False

    chave = ("unidade", organizacao.pk, identificador)
    cache = _cache_requisicao(requisicao)
    if chave not in cache:
        unidade = _buscar_por_id(Unidade, identificador)
        if unidade is not None and unidade.organizacao_id != organizacao.pk:
            unidade = None
        cache[chave] = unidade
    return cache[chave], True


def _obter_vinculo(usuario: Any, organizacao: Organizacao) -> VinculoOrganizacao | None:
    """Busca o vínculo organizacional sem consultas auxiliares desnecessárias."""
    return VinculoOrganizacao.objects.filter(usuario=usuario, organizacao=organizacao).first()


def _unidade_autorizada(vinculo: VinculoOrganizacao, unidade: Unidade) -> bool:
    """Unidade precisa ser da organização e ter vínculo de unidade ativo."""
    if unidade.pk is None or unidade.organizacao_id != vinculo.organizacao_id:
        return False
    return vinculo.vinculos_unidades.filter(
        unidade_id=unidade.pk,
        estado=VinculoUnidade.Estado.ATIVO,
    ).exists()


def usuario_pode(
    usuario: Any,
    organizacao: Any,
    modulo: str,
    operacao: str,
    unidade: Any = None,
) -> bool:
    """Resolve se o usuário pode executar `modulo.operacao` na organização.

    A composição de operações vem do perfil do vínculo e das permissões
    individuais (adicional amplia; restritiva vence). Sem vínculo ativo na
    organização informada não há autorização, independentemente de perfil
    ou vínculo do usuário em outra organização.
    """
    if usuario is None or not getattr(usuario, "is_authenticated", False):
        return False
    organizacao_resolvida = _buscar_por_id(Organizacao, organizacao)
    if organizacao_resolvida is None or not modulo or not operacao:
        return False
    if organizacao_resolvida.estado != Organizacao.Estado.ATIVA:
        return False

    vinculo = _obter_vinculo(usuario, organizacao_resolvida)
    if vinculo is None or vinculo.estado != VinculoOrganizacao.Estado.ATIVO:
        return False

    if unidade is not None:
        unidade_resolvida = _buscar_por_id(Unidade, unidade)
        if unidade_resolvida is None or not _unidade_autorizada(vinculo, unidade_resolvida):
            return False

    codigo = f"{modulo}.{operacao}"
    return codigo in permissoes_efetivas(vinculo)


class PermissaoModulo(BasePermission):
    """Permissão DRF parametrizável por módulo e operação.

    Pode ser usada como instância em ``permission_classes`` —
    ``PermissaoModulo("financeiro", "receber")`` — porque ``__call__``
    devolve a própria instância quando o DRF a inicializa. Também pode ser
    estendida declarando ``modulo`` e ``operacao`` como atributos de classe.
    """

    message = "Você não tem permissão para executar esta operação."
    modulo: str | None = None
    operacao: str | None = None

    def __init__(self, modulo: str | None = None, operacao: str | None = None) -> None:
        if modulo is not None:
            self.modulo = modulo
        if operacao is not None:
            self.operacao = operacao

    def __call__(self) -> "PermissaoModulo":
        return self

    def has_permission(self, request: Any, view: Any) -> bool:
        usuario = getattr(request, "user", None)
        if usuario is None or not getattr(usuario, "is_authenticated", False):
            return False

        modulo = self.modulo or getattr(view, "modulo_permissao", None)
        operacao = self.operacao or getattr(view, "operacao_permissao", None)
        if not modulo or not operacao:
            return False

        organizacao = resolver_organizacao_requisicao(request)
        if organizacao is None:
            return False

        unidade, unidade_exigida = _resolver_unidade_requisicao(request, organizacao)
        if unidade_exigida and unidade is None:
            return False

        chave = (
            "permissao",
            usuario.pk,
            organizacao.pk,
            unidade.pk if unidade else None,
            modulo,
            operacao,
        )
        cache = _cache_requisicao(request)
        if chave not in cache:
            cache[chave] = usuario_pode(
                usuario,
                organizacao,
                modulo,
                operacao,
                unidade=unidade,
            )
        return bool(cache[chave])


def permissao_modulo(modulo: str, operacao: str) -> type[PermissaoModulo]:
    """Fábrica de classe de permissão para ``permission_classes`` do DRF."""

    class PermissaoModuloConfigurada(PermissaoModulo):
        pass

    PermissaoModuloConfigurada.modulo = modulo
    PermissaoModuloConfigurada.operacao = operacao
    PermissaoModuloConfigurada.__name__ = f"Permissao{modulo.title()}{operacao.title()}"
    return PermissaoModuloConfigurada
