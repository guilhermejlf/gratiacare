"""Step definitions dos cenários de unidades e estrutura da organização."""

import pytest
from django.core.exceptions import ValidationError
from pytest_bdd import given, scenarios, then, when

from apps.organizacoes.modelos import Organizacao, PermissaoUnidade, Unidade
from apps.organizacoes.servicos import (
    cadastrar_organizacao,
    cadastrar_unidade,
    conceder_permissao_unidade,
    configurar_compartilhamento_modulo,
    definir_administracao_unidade,
    modulo_compartilhavel_entre_unidades,
    permissoes_da_unidade,
)

scenarios("features/unidades_estrutura.feature")

pytestmark = pytest.mark.django_db

CNPJ_VALIDO = "11222333000181"


# --- Contexto ---


@given("que existe uma organização ativa com sua primeira unidade", target_fixture="organizacao")
def organizacao_com_primeira_unidade():
    return cadastrar_organizacao(
        documento=CNPJ_VALIDO,
        nome="Clínica Sintética",
        nome_unidade="Unidade Matriz",
        nome_responsavel="Responsável Sintético",
        email_responsavel="responsavel.sintetico@example.com",
    )


# --- Cadastro de unidade adicional ---


@when(
    "o administrador cadastra uma segunda unidade na organização",
    target_fixture="segunda_unidade",
)
def cadastra_segunda_unidade(organizacao):
    return cadastrar_unidade(organizacao=organizacao, nome="Unidade Filial")


@then("a unidade é criada vinculada à mesma organização")
def unidade_vinculada(segunda_unidade, organizacao):
    assert segunda_unidade.pk is not None
    assert segunda_unidade.organizacao == organizacao


@then("a organização passa a ter duas unidades ativas")
def organizacao_com_duas_unidades(organizacao):
    assert Unidade.objects.filter(organizacao=organizacao).count() == 2


# --- Estrutura centralizada ---


@given("que a organização opera na modalidade de contas centralizada")
def organizacao_centralizada(organizacao):
    organizacao.estrutura = Organizacao.Estrutura.CENTRALIZADA
    organizacao.save()


@when("a administração e os vínculos são consultados por unidade", target_fixture="permissoes")
def consulta_administracao_por_unidade(organizacao):
    conceder_permissao_unidade(
        unidade=Unidade.objects.get(organizacao=organizacao),
        permissao="gerenciar_agenda",
    )
    return permissoes_da_unidade(Unidade.objects.get(organizacao=organizacao))


@then("o gerenciamento ocorre pela organização, respeitando permissões por unidade")
def gerenciamento_pela_organizacao(organizacao, permissoes):
    assert organizacao.estrutura == Organizacao.Estrutura.CENTRALIZADA
    unidade = Unidade.objects.get(organizacao=organizacao)
    assert unidade.administracao_propria is False
    assert "gerenciar_agenda" in permissoes
    with pytest.raises(ValidationError):
        definir_administracao_unidade(unidade=unidade, administracao_propria=True)


# --- Estrutura independente ---


@given("que a organização opera na modalidade de contas independentes")
def organizacao_independente(organizacao):
    organizacao.estrutura = Organizacao.Estrutura.INDEPENDENTE
    organizacao.save()


@when(
    "uma unidade possui administração e credenciais próprias conforme regras contratuais",
    target_fixture="unidade_independente",
)
def unidade_com_administracao_propria(organizacao):
    unidade = Unidade.objects.get(organizacao=organizacao)
    return definir_administracao_unidade(
        unidade=unidade,
        administracao_propria=True,
        credenciais_proprias=True,
    )


@then("a unidade administra seus dados de forma independente, dentro das regras da plataforma")
def unidade_independente_confirmada(unidade_independente, organizacao):
    assert unidade_independente.administracao_propria is True
    assert unidade_independente.credenciais_proprias is True
    assert unidade_independente.organizacao == organizacao
    assert organizacao.estrutura == Organizacao.Estrutura.INDEPENDENTE


# --- Compartilhamento entre unidades por módulo ---


@when(
    "um dado marcado como compartilhável entre unidades é acessado por outra unidade "
    "da mesma organização",
    target_fixture="resultado_compartilhamento",
)
def dado_compartilhado_entre_unidades(organizacao):
    configurar_compartilhamento_modulo(
        organizacao=organizacao, modulo="pacientes", compartilhavel=True
    )
    segunda = cadastrar_unidade(organizacao=organizacao, nome="Unidade Filial")
    return {
        "segunda_unidade": segunda,
        "pacientes": modulo_compartilhavel_entre_unidades(
            organizacao=organizacao, modulo="pacientes"
        ),
        "agenda": modulo_compartilhavel_entre_unidades(organizacao=organizacao, modulo="agenda"),
    }


@then("o compartilhamento respeita as regras específicas configuradas para aquele módulo")
def compartilhamento_respeita_modulo(resultado_compartilhamento, organizacao):
    assert resultado_compartilhamento["segunda_unidade"].organizacao == organizacao
    assert resultado_compartilhamento["pacientes"] is True
    assert resultado_compartilhamento["agenda"] is False


# --- Testes unitários ---


def test_cadastrar_unidade_rejeita_organizacao_inativa():
    organizacao = organizacao_com_primeira_unidade()
    organizacao.estado = Organizacao.Estado.INATIVA
    organizacao.save()

    with pytest.raises(ValidationError):
        cadastrar_unidade(organizacao=organizacao, nome="Unidade Filial")

    assert Unidade.objects.filter(organizacao=organizacao).count() == 1


def test_estrutura_padrao_da_organizacao_e_centralizada():
    organizacao = organizacao_com_primeira_unidade()
    assert organizacao.estrutura == Organizacao.Estrutura.CENTRALIZADA


# --- Testes de borda ---


def test_permissao_rejeita_unidade_de_outra_organizacao():
    organizacao = organizacao_com_primeira_unidade()
    outra = Organizacao.objects.create(
        natureza=Organizacao.NaturezaContratual.JURIDICA,
        documento="12345678000195",
        nome="Outra Clínica Sintética",
    )
    unidade_alheia = Unidade.objects.get(organizacao=organizacao)

    registro = PermissaoUnidade(
        organizacao=outra,
        unidade=unidade_alheia,
        permissao="gerenciar_agenda",
    )
    with pytest.raises(ValidationError):
        registro.full_clean()

    assert PermissaoUnidade.objects.filter(organizacao=outra).count() == 0


def test_compartilhamento_nao_vaza_para_outra_organizacao():
    organizacao = organizacao_com_primeira_unidade()
    outra = Organizacao.objects.create(
        natureza=Organizacao.NaturezaContratual.JURIDICA,
        documento="12345678000195",
        nome="Outra Clínica Sintética",
    )
    configurar_compartilhamento_modulo(
        organizacao=organizacao, modulo="pacientes", compartilhavel=True
    )

    assert modulo_compartilhavel_entre_unidades(organizacao=organizacao, modulo="pacientes")
    assert not modulo_compartilhavel_entre_unidades(organizacao=outra, modulo="pacientes")


def test_estrutura_invalida_e_rejeitada():
    organizacao = organizacao_com_primeira_unidade()
    organizacao.estrutura = "hibrida"
    with pytest.raises(ValidationError):
        organizacao.full_clean()


def test_permissao_duplicada_na_mesma_unidade_e_rejeitada():
    organizacao = organizacao_com_primeira_unidade()
    unidade = Unidade.objects.get(organizacao=organizacao)
    conceder_permissao_unidade(unidade=unidade, permissao="gerenciar_agenda")

    with pytest.raises(ValidationError):
        conceder_permissao_unidade(unidade=unidade, permissao="gerenciar_agenda")

    assert permissoes_da_unidade(unidade) == ["gerenciar_agenda"]


def test_credenciais_proprias_sem_administracao_rejeitadas_na_centralizada():
    organizacao = organizacao_com_primeira_unidade()
    unidade = Unidade.objects.get(organizacao=organizacao)

    with pytest.raises(ValidationError):
        definir_administracao_unidade(unidade=unidade, credenciais_proprias=True)

    unidade.refresh_from_db()
    assert unidade.administracao_propria is False
    assert unidade.credenciais_proprias is False
