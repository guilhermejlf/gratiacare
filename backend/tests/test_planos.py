"""Testes de planos comerciais, recursos configuráveis e limites."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone
from pytest_bdd import given, parsers, scenarios, then, when

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.organizacoes.modelos_planos import (
    Assinatura,
    Plano,
    Recurso,
    RecursoDePlano,
)
from apps.organizacoes.seeds_planos import carregar_dados_iniciais

scenarios("features/planos_e_limites.feature")

pytestmark = pytest.mark.django_db

CNPJ = "11222333000181"


def criar_organizacao(nome="Clínica Sintética"):
    return Organizacao.objects.create(documento=CNPJ, nome=nome)


def criar_plano(**kwargs):
    padrao = {
        "nome": "Plano Sintético",
        "preco_base": Decimal("100.00"),
        "unidades_incluidas": 1,
        "preco_unidade_extra": Decimal("50.00"),
        "limite_unidades": 2,
        "limite_profissionais": 5,
        "limite_usuarios": 10,
        "dias_teste": 0,
    }
    padrao.update(kwargs)
    return Plano.objects.create(**padrao)


# --- Passos BDD compartilhados ---


@given(
    "que o administrador da plataforma configura um plano com limites de "
    "unidades, profissionais e usuários",
    target_fixture="plano",
)
def plano_com_limites():
    return criar_plano()


@given("habilita recursos específicos para esse plano")
def habilitar_recursos(plano):
    agenda = Recurso.objects.create(codigo="agenda", descricao="Agenda")
    relatorios = Recurso.objects.create(codigo="relatorios", descricao="Relatórios")
    RecursoDePlano.objects.create(plano=plano, recurso=agenda, habilitado=True)
    RecursoDePlano.objects.create(plano=plano, recurso=relatorios, habilitado=False)


@given(
    parsers.parse("que uma organização assina um plano com limite de {limite:d} unidades"),
    target_fixture="assinatura",
)
def organizacao_assina_plano(limite):
    plano = criar_plano(nome=f"Plano Limite {limite}", limite_unidades=limite)
    return Assinatura.objects.create(organizacao=criar_organizacao(), plano=plano)


@given(parsers.parse("a organização possui {quantidade:d} unidade"))
def organizacao_possui_unidade(assinatura, quantidade):
    for indice in range(quantidade):
        Unidade.objects.create(organizacao=assinatura.organizacao, nome=f"Unidade {indice}")


@given(parsers.parse("a organização já possui {quantidade:d} unidades"))
def organizacao_ja_possui_unidades(assinatura, quantidade):
    for indice in range(quantidade):
        Unidade.objects.create(organizacao=assinatura.organizacao, nome=f"Unidade {indice}")


@when("ela inclui uma segunda unidade", target_fixture="unidade")
def incluir_segunda_unidade(assinatura):
    return assinatura.incluir_unidade("Segunda Unidade")


@when("ela tenta incluir uma terceira unidade", target_fixture="erro")
def tentar_terceira_unidade(assinatura):
    with pytest.raises(ValidationError) as erro:
        assinatura.incluir_unidade("Terceira Unidade")
    return erro.value


@when(
    "o administrador da plataforma altera recursos e limites de um plano existente",
    target_fixture="plano",
)
def alterar_plano_existente():
    plano = criar_plano(nome="Plano Alterável")
    plano.limite_unidades = 9
    plano.dias_teste = 30
    plano.save()
    RecursoDePlano.objects.create(
        plano=plano,
        recurso=Recurso.objects.create(codigo="whatsapp", descricao="WhatsApp"),
        habilitado=True,
    )
    return plano


@given(
    "que o plano possui período de teste gratuito com duração configurada", target_fixture="plano"
)
def plano_com_teste_gratuito():
    return criar_plano(nome="Plano Trial", dias_teste=14)


@when("uma organização contrata o plano", target_fixture="assinatura")
def organizacao_contrata_plano(plano):
    return Assinatura.objects.create(organizacao=criar_organizacao(), plano=plano)


@then("o plano passa a valer para novas contratações com essas configurações")
def plano_vale_com_configuracoes(plano):
    plano.refresh_from_db()
    assert plano.limite_unidades == 2
    assert plano.limite_profissionais == 5
    assert plano.limite_usuarios == 10


@then("as funcionalidades habilitadas são controladas por configuração de recursos")
def funcionalidades_por_configuracao(plano):
    assert plano.recurso_habilitado("agenda") is True
    assert plano.recurso_habilitado("relatorios") is False
    assert plano.recurso_habilitado("inexistente") is False


@then("a inclusão é permitida e a utilização é registrada")
def inclusao_permitida(assinatura, unidade):
    assert unidade.pk is not None
    assert assinatura.uso_unidades() == 2


@then("a inclusão é bloqueada ou sinalizada conforme a política comercial configurada")
def inclusao_bloqueada(assinatura, erro):
    assert "unidades" in erro.message_dict
    assert assinatura.uso_unidades() == 2


@then("as novas configurações passam a valer sem alteração no código da aplicação")
def novas_configuracoes_vigem(plano):
    plano.refresh_from_db()
    assert plano.limite_unidades == 9
    assert plano.recurso_habilitado("whatsapp") is True


@then("a assinatura inicia em período de teste pela duração configurada")
def assinatura_em_teste(assinatura):
    assert assinatura.estado == Assinatura.Estado.TESTE
    assert assinatura.fim_teste == assinatura.inicio + timedelta(days=14)
    assert assinatura.em_periodo_teste() is True


# --- Testes unitários ---


def test_plano_possui_nome_preco_e_limites_configuraveis():
    plano = criar_plano()

    assert plano.nome == "Plano Sintético"
    assert plano.preco_base == Decimal("100.00")
    assert plano.limite_unidades == 2
    assert plano.limite_profissionais == 5
    assert plano.limite_usuarios == 10


def test_limite_nulo_significa_ilimitado():
    plano = criar_plano(limite_unidades=None)

    assert plano.quantidade_permitida("limite_unidades", 10_000) is True


def test_limite_conhecido_impoe_fronteira():
    plano = criar_plano(limite_profissionais=3)

    assert plano.quantidade_permitida("limite_profissionais", 3) is True
    assert plano.quantidade_permitida("limite_profissionais", 4) is False


def test_limite_desconhecido_e_rejeitado():
    plano = criar_plano()

    with pytest.raises(ValidationError):
        plano.quantidade_permitida("limite_inexistente", 1)


def test_recurso_responde_por_configuracao():
    plano = criar_plano()
    recurso = Recurso.objects.create(codigo="whatsapp", descricao="WhatsApp")

    assert plano.recurso_habilitado("whatsapp") is False

    vinculo = RecursoDePlano.objects.create(plano=plano, recurso=recurso, habilitado=False)
    assert plano.recurso_habilitado("whatsapp") is False

    vinculo.habilitado = True
    vinculo.save()
    assert plano.recurso_habilitado("whatsapp") is True


def test_preco_mensal_hibrido_cobra_unidade_extra():
    plano = criar_plano(
        preco_base=Decimal("200.00"),
        unidades_incluidas=1,
        preco_unidade_extra=Decimal("80.00"),
    )

    assert plano.preco_mensal(1) == Decimal("200.00")
    assert plano.preco_mensal(3) == Decimal("360.00")


def test_assinatura_sem_teste_inicia_ativa():
    assinatura = Assinatura.objects.create(
        organizacao=criar_organizacao(), plano=criar_plano(dias_teste=0)
    )

    assert assinatura.estado == Assinatura.Estado.ATIVA
    assert assinatura.em_periodo_teste() is False


def test_periodo_de_teste_expira_na_data_configurada():
    inicio = timezone.localdate() - timedelta(days=20)
    assinatura = Assinatura.objects.create(
        organizacao=criar_organizacao(),
        plano=criar_plano(dias_teste=14),
        inicio=inicio,
    )

    assert assinatura.fim_teste == inicio + timedelta(days=14)
    assert assinatura.em_periodo_teste() is False


def test_alteracao_de_plano_via_dados_sem_codigo_novo():
    plano = criar_plano(limite_usuarios=5)
    assinatura = Assinatura.objects.create(organizacao=criar_organizacao(), plano=plano)

    plano.limite_usuarios = 50
    plano.save()

    assert assinatura.plano.quantidade_permitida("limite_usuarios", 6) is True
    assert assinatura.plano.quantidade_permitida("limite_usuarios", 51) is False


def test_seed_carrega_planos_e_recursos_de_forma_idempotente():
    planos_primeira = carregar_dados_iniciais()
    planos_segunda = carregar_dados_iniciais()

    assert Plano.objects.count() == len(planos_primeira) == len(planos_segunda)
    essencial = Plano.objects.get(nome="Essencial")
    assert essencial.recurso_habilitado("agenda") is True
    assert essencial.recurso_habilitado("whatsapp") is False
    assert essencial.preco_mensal(2) == essencial.preco_base + essencial.preco_unidade_extra


# --- Testes de borda adicionados pelo QA ---


def test_limite_zero_bloqueia_qualquer_quantidade():
    plano = criar_plano(limite_unidades=0)

    assert plano.quantidade_permitida("limite_unidades", 0) is True
    assert plano.quantidade_permitida("limite_unidades", 1) is False


def test_assinatura_com_limite_zero_nao_inclui_unidade():
    assinatura = Assinatura.objects.create(
        organizacao=criar_organizacao(),
        plano=criar_plano(nome="Plano Zero", limite_unidades=0),
    )

    with pytest.raises(ValidationError):
        assinatura.incluir_unidade("Qualquer Unidade")

    assert assinatura.uso_unidades() == 0


def test_preco_mensal_abaixo_das_unidades_incluidas_cobra_so_base():
    plano = criar_plano(
        preco_base=Decimal("100.00"),
        unidades_incluidas=3,
        preco_unidade_extra=Decimal("50.00"),
    )

    assert plano.preco_mensal(0) == Decimal("100.00")
    assert plano.preco_mensal(2) == Decimal("100.00")
    assert plano.preco_mensal(4) == Decimal("150.00")


def test_recurso_inexistente_retorna_desabilitado():
    plano = criar_plano()

    assert plano.recurso_habilitado("recurso-que-nao-existe") is False


def test_recurso_duplicado_no_mesmo_plano_e_rejeitado():
    from django.db import IntegrityError

    plano = criar_plano()
    recurso = Recurso.objects.create(codigo="agenda", descricao="Agenda")
    RecursoDePlano.objects.create(plano=plano, recurso=recurso)

    with pytest.raises(IntegrityError):
        RecursoDePlano.objects.create(plano=plano, recurso=recurso, habilitado=False)


def test_seed_duplicada_nao_sobrescreve_alteracao_feita_via_dados():
    carregar_dados_iniciais()

    essencial = Plano.objects.get(nome="Essencial")
    essencial.limite_usuarios = 99
    essencial.save()

    carregar_dados_iniciais()

    essencial.refresh_from_db()
    assert essencial.limite_usuarios == 99
    assert RecursoDePlano.objects.filter(plano=essencial).count() == 2
