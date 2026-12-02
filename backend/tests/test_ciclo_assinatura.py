"""Suspensão por inadimplência e cancelamento sem exclusão de dados (ORG-029, ORG-030)."""

from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao, Unidade
from apps.organizacoes.modelos_pagamento import Pagamento
from apps.organizacoes.modelos_planos import Assinatura, Plano
from apps.organizacoes.modelos_uso import RegistroUso
from apps.organizacoes.servicos_assinatura import (
    acesso_permitido,
    cancelar_assinatura,
    mudar_estado,
    politica_acesso_vigente,
    suspender_assinatura,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def plano():
    return Plano.objects.create(nome="Plano do ciclo", preco_base=Decimal("100.00"))


@pytest.fixture
def organizacao():
    return Organizacao.objects.create(nome="Clínica sintética", documento="11222333000181")


@pytest.fixture
def assinatura(organizacao, plano):
    return Assinatura.objects.create(
        organizacao=organizacao, plano=plano, estado="ativa", confirmada=True
    )


@pytest.fixture
def dados_da_organizacao(assinatura):
    """Cria dados vinculados que nunca podem ser excluídos pelo ciclo de vida."""
    unidade = Unidade.objects.create(organizacao=assinatura.organizacao, nome="Unidade A")
    Unidade.objects.create(organizacao=assinatura.organizacao, nome="Unidade B")
    ContatoOrganizacao.objects.create(
        organizacao=assinatura.organizacao, nome="Contato sintético", email="contato@example.com"
    )
    RegistroUso.objects.create(organizacao=assinatura.organizacao, recurso="unidade", quantidade=2)
    Pagamento.objects.create(
        organizacao=assinatura.organizacao,
        assinatura=assinatura,
        valor=Decimal("100.00"),
        id_externo="evt-sintetico-1",
    )
    return unidade


def _retrato(assinatura):
    return {
        "organizacao": Organizacao.objects.filter(pk=assinatura.organizacao_id).count(),
        "unidades": Unidade.objects.filter(organizacao=assinatura.organizacao).count(),
        "contatos": ContatoOrganizacao.objects.filter(organizacao=assinatura.organizacao).count(),
        "registros_uso": RegistroUso.objects.filter(organizacao=assinatura.organizacao).count(),
        "pagamentos": Pagamento.objects.filter(assinatura=assinatura).count(),
        "historico": assinatura.historico.count(),
    }


def test_suspensao_por_inadimplencia_registra_historico(assinatura):
    atual = suspender_assinatura(assinatura=assinatura)
    assert atual.estado == "suspensa"
    evento = atual.historico.last()
    assert evento.estado_anterior["estado"] == "ativa"
    assert evento.estado_novo["estado"] == "suspensa"


def test_suspensao_nao_exclui_dados(assinatura, dados_da_organizacao):
    antes = _retrato(assinatura)
    atual = suspender_assinatura(assinatura=assinatura)
    depois = _retrato(atual)
    for chave in ("organizacao", "unidades", "contatos", "registros_uso", "pagamentos"):
        assert depois[chave] == antes[chave] > 0
    assert depois["historico"] == antes["historico"] + 1


def test_cancelamento_registra_historico(assinatura):
    atual = cancelar_assinatura(assinatura=assinatura)
    assert atual.estado == "cancelada"
    assert atual.historico.last().estado_novo["estado"] == "cancelada"


def test_cancelamento_nao_exclui_dados(assinatura, dados_da_organizacao):
    antes = _retrato(assinatura)
    atual = cancelar_assinatura(assinatura=assinatura)
    depois = _retrato(atual)
    for chave in ("organizacao", "unidades", "contatos", "registros_uso", "pagamentos"):
        assert depois[chave] == antes[chave] > 0
    assert depois["historico"] == antes["historico"] + 1


def test_restricao_configuravel_por_estado(assinatura, plano):
    assert politica_acesso_vigente(assinatura=assinatura) == "acesso_normal"
    plano.restricoes_acesso = {
        "ativa": "somente_leitura",
        "suspensa": "somente_leitura",
        "cancelada": "bloqueio_total",
    }
    plano.save()
    assinatura.refresh_from_db()
    assert politica_acesso_vigente(assinatura=assinatura) == "somente_leitura"
    assert acesso_permitido(assinatura=assinatura)
    atual = suspender_assinatura(assinatura=assinatura)
    assert politica_acesso_vigente(assinatura=atual) == "somente_leitura"
    assert acesso_permitido(assinatura=atual)
    atual = cancelar_assinatura(assinatura=atual)
    assert politica_acesso_vigente(assinatura=atual) == "bloqueio_total"
    assert not acesso_permitido(assinatura=atual)


def test_suspensa_politica_padrao_e_interruptor(assinatura, plano):
    atual = suspender_assinatura(assinatura=assinatura)
    assert politica_acesso_vigente(assinatura=atual) == "bloqueio_total"
    assert not acesso_permitido(assinatura=atual)
    plano.bloquear_acesso_suspensa = False
    plano.save()
    atual.refresh_from_db()
    assert politica_acesso_vigente(assinatura=atual) == "acesso_normal"
    assert acesso_permitido(assinatura=atual)


def test_configuracao_de_restricao_invalida_rejeitada(plano):
    plano.restricoes_acesso = {"suspensa": "politica_inexistente"}
    with pytest.raises(ValidationError):
        plano.save()
    plano.refresh_from_db()
    plano.restricoes_acesso = {"estado_inventado": "bloqueio_total"}
    with pytest.raises(ValidationError):
        plano.save()


def test_transicoes_invalidas_rejeitadas(assinatura):
    cancelada = cancelar_assinatura(assinatura=assinatura)
    with pytest.raises(ValidationError):
        suspender_assinatura(assinatura=cancelada)
    with pytest.raises(ValidationError):
        cancelar_assinatura(assinatura=cancelada)
    with pytest.raises(ValidationError):
        mudar_estado(assinatura=cancelada, novo_estado="ativa", manual=True)
    cancelada.refresh_from_db()
    assert cancelada.estado == "cancelada"


def test_suspensa_repetida_rejeitada(assinatura):
    atual = suspender_assinatura(assinatura=assinatura)
    with pytest.raises(ValidationError):
        suspender_assinatura(assinatura=atual)
    atual.refresh_from_db()
    assert atual.estado == "suspensa"


def test_cancelar_assinatura_suspensa_e_valido(assinatura, dados_da_organizacao):
    suspensa = suspender_assinatura(assinatura=assinatura)
    antes = _retrato(suspensa)
    cancelada = cancelar_assinatura(assinatura=suspensa)
    assert cancelada.estado == "cancelada"
    depois = _retrato(cancelada)
    for chave in ("organizacao", "unidades", "contatos", "registros_uso", "pagamentos"):
        assert depois[chave] == antes[chave] > 0
    assert depois["historico"] == antes["historico"] + 1


def test_cancelada_nao_volta_para_nenhum_estado(assinatura):
    cancelada = cancelar_assinatura(assinatura=assinatura)
    for destino in ("teste", "ativa", "suspensa"):
        with pytest.raises(ValidationError):
            mudar_estado(assinatura=cancelada, novo_estado=destino, manual=True)
    cancelada.refresh_from_db()
    assert cancelada.estado == "cancelada"


def test_ciclo_nao_toca_dados_de_outra_organizacao(assinatura, plano):
    outra = Organizacao.objects.create(nome="Outra clínica sintética", documento="11444777000161")
    outra_assinatura = Assinatura.objects.create(
        organizacao=outra, plano=plano, estado="ativa", confirmada=True
    )
    Unidade.objects.create(organizacao=outra, nome="Unidade externa")
    suspender_assinatura(assinatura=assinatura)
    cancelar_assinatura(assinatura=assinatura)
    outra_assinatura.refresh_from_db()
    assert outra_assinatura.estado == "ativa"
    assert Unidade.objects.filter(organizacao=outra).count() == 1
    assert Organizacao.objects.filter(pk=outra.pk).exists()


def test_restricao_independente_entre_planos(assinatura, plano):
    outro_plano = Plano.objects.create(
        nome="Plano tolerante",
        preco_base=Decimal("50.00"),
        restricoes_acesso={
            "teste": "acesso_normal",
            "ativa": "acesso_normal",
            "suspensa": "somente_leitura",
            "cancelada": "bloqueio_total",
        },
    )
    outra = Organizacao.objects.create(nome="Clínica tolerante", documento="11444777000161")
    outra_assinatura = Assinatura.objects.create(
        organizacao=outra, plano=outro_plano, estado="ativa", confirmada=True
    )
    suspensa_padrao = suspender_assinatura(assinatura=assinatura)
    suspensa_tolerante = suspender_assinatura(assinatura=outra_assinatura)
    assert politica_acesso_vigente(assinatura=suspensa_padrao) == "bloqueio_total"
    assert politica_acesso_vigente(assinatura=suspensa_tolerante) == "somente_leitura"


def test_politica_do_estado_teste_e_configuravel(organizacao):
    plano_teste = Plano.objects.create(
        nome="Plano de teste",
        preco_base=Decimal("10.00"),
        dias_teste=14,
        restricoes_acesso={
            "teste": "somente_leitura",
            "ativa": "acesso_normal",
            "suspensa": "bloqueio_total",
            "cancelada": "bloqueio_total",
        },
    )
    assinatura_teste = Assinatura.objects.create(
        organizacao=organizacao, plano=plano_teste, confirmada=False
    )
    assert assinatura_teste.estado == "teste"
    assert politica_acesso_vigente(assinatura=assinatura_teste) == "somente_leitura"
