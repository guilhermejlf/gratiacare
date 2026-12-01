"""Ciclo comercial de assinaturas, trial e histórico persistente."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from pytest_bdd import given, scenario, then, when

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.organizacoes.modelos_planos import (
    Assinatura,
    ItemAssinatura,
    Plano,
    Recurso,
    RecursoDePlano,
)
from apps.organizacoes.servicos_assinatura import (
    acesso_permitido,
    alterar_plano,
    confirmar_assinatura,
    contratar_assinatura,
    mudar_estado,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def plano():
    return Plano.objects.create(nome="Plano sintético", preco_base=100, dias_teste=17)


@pytest.fixture
def organizacao():
    return Organizacao.objects.create(nome="Organização sintética", documento="11222333000181")


@pytest.fixture
def assinatura(organizacao, plano):
    return contratar_assinatura(organizacao=organizacao, plano=plano)


@pytest.mark.parametrize("dias", [0, 1, 17, 45])
def test_trial_configurado(organizacao, plano, dias):
    plano.dias_teste = dias
    plano.save()
    assinatura = contratar_assinatura(organizacao=organizacao, plano=plano)
    assert assinatura.estado == ("teste" if dias else "suspensa")
    assert assinatura.fim_teste == (assinatura.inicio + timedelta(days=dias) if dias else None)
    if dias:
        assert assinatura.em_periodo_teste(assinatura.fim_teste - timedelta(days=1))
        assert not assinatura.em_periodo_teste(assinatura.fim_teste)


def test_confirmacao_ativa_sem_retornar_ao_trial(assinatura):
    atual = confirmar_assinatura(assinatura=assinatura)
    atual.save()
    atual.refresh_from_db()
    assert atual.estado == "ativa"
    assert atual.fim_teste == assinatura.fim_teste
    assert atual.historico.count() == 3
    evento = atual.historico.last()
    assert evento.estado_anterior["estado"] == "teste"
    assert evento.estado_novo["estado"] == "ativa"
    assert evento.quando is not None


def test_ativacao_manual(assinatura, plano):
    plano.ativacao_automatica = False
    plano.save()
    atual = confirmar_assinatura(assinatura=assinatura)
    assert atual.estado == "teste"
    with pytest.raises(ValidationError):
        mudar_estado(assinatura=atual, novo_estado="ativa")
    atual = mudar_estado(assinatura=atual, novo_estado="ativa", manual=True)
    assert atual.estado == "ativa"


def test_ativacao_sem_confirmacao_rejeitada(assinatura):
    quantidade = assinatura.historico.count()
    with pytest.raises(ValidationError):
        mudar_estado(assinatura=assinatura, novo_estado="ativa", manual=True)
    assert assinatura.historico.count() == quantidade


@pytest.mark.parametrize(
    "origem,destino",
    [
        (origem, destino)
        for origem in Assinatura.Estado.values
        for destino in Assinatura.Estado.values
    ],
)
def test_matriz_de_transicoes(organizacao, plano, origem, destino):
    plano.dias_teste = 0
    plano.save()
    assinatura = Assinatura.objects.create(
        organizacao=organizacao, plano=plano, estado=origem, confirmada=True
    )
    antes = assinatura.historico.count()
    if destino in Assinatura.TRANSICOES[origem]:
        atual = mudar_estado(assinatura=assinatura, novo_estado=destino)
        assert atual.estado == destino
        evento = atual.historico.last()
        assert evento.estado_anterior["estado"] == origem
        assert evento.estado_novo["estado"] == destino
        assert atual.historico.count() == antes + 1
    else:
        with pytest.raises(ValidationError):
            mudar_estado(assinatura=assinatura, novo_estado=destino)
        assinatura.refresh_from_db()
        assert assinatura.estado == origem
        assert assinatura.historico.count() == antes


def test_plano_cobranca_itens_e_trial_congelado(assinatura, plano):
    fim = assinatura.fim_teste
    plano.dias_teste = 80
    plano.preco_base = Decimal("150.00")
    plano.save()
    evento = assinatura.historico.last()
    assert evento.tipo == "plano"
    assert evento.estado_anterior["dias_teste"] == 17
    assert evento.estado_novo["dias_teste"] == 80
    novo = Plano.objects.create(nome="Outro plano", preco_base=200, dias_teste=90)
    atual = alterar_plano(assinatura=assinatura, plano=novo)
    assert atual.fim_teste == fim
    assert atual.historico.last().estado_anterior["plano_id"] == plano.pk
    assert atual.historico.last().estado_novo["plano_id"] == novo.pk
    atual.valor_cobranca = Decimal("210.00")
    atual.save()
    evento = atual.historico.last()
    assert evento.tipo == "cobranca"
    assert evento.estado_anterior["valor_cobranca"] == "200.00"
    assert evento.estado_novo["valor_cobranca"] == "210.00"
    item = ItemAssinatura.objects.create(
        organizacao=assinatura.organizacao,
        assinatura=assinatura,
        descricao="Unidade extra",
        quantidade=1,
        valor_unitario=50,
    )
    assert assinatura.historico.last().estado_anterior == {}
    item.quantidade = 2
    item.save()
    assert assinatura.historico.last().estado_anterior["quantidade"] == 1
    assert assinatura.historico.last().estado_novo["quantidade"] == 2
    item.delete()
    assert assinatura.historico.last().estado_novo == {}


def test_item_rejeita_outro_tenant(assinatura):
    outra = Organizacao.objects.create(nome="Outra sintética", documento="11444777000161")
    with pytest.raises(ValidationError):
        ItemAssinatura.objects.create(
            organizacao=outra, assinatura=assinatura, descricao="Extra", valor_unitario=10
        )
    assert assinatura.itens.count() == 0


@pytest.mark.parametrize("automatica", [True, False])
def test_contratacao_confirmada_sem_trial(organizacao, plano, automatica):
    plano.dias_teste = 0
    plano.ativacao_automatica = automatica
    plano.save()
    atual = contratar_assinatura(organizacao=organizacao, plano=plano, confirmada=True)
    assert atual.estado == ("ativa" if automatica else "suspensa")
    assert atual.fim_teste is None


def test_recursos_do_plano_geram_historico(assinatura, plano):
    recurso = Recurso.objects.create(codigo="agenda", descricao="Agenda")
    vinculo = RecursoDePlano.objects.create(plano=plano, recurso=recurso)
    assert assinatura.historico.last().estado_anterior == {}
    vinculo.habilitado = False
    vinculo.save()
    evento = assinatura.historico.last()
    assert evento.tipo == "plano"
    assert evento.estado_anterior["habilitado"] is True
    assert evento.estado_novo["habilitado"] is False
    vinculo.delete()
    assert assinatura.historico.last().estado_novo == {}


def test_nao_transfere_assinatura_entre_tenants(assinatura):
    original = assinatura.organizacao_id
    outra = Organizacao.objects.create(nome="Outra sintética", documento="11444777000161")
    assinatura.organizacao = outra
    with pytest.raises(ValidationError):
        assinatura.save()
    assinatura.refresh_from_db()
    assert assinatura.organizacao_id == original


def test_referencia_antiga_nao_reabre_cancelada(assinatura):
    mudar_estado(assinatura=assinatura, novo_estado="cancelada")
    with pytest.raises(ValidationError):
        confirmar_assinatura(assinatura=assinatura)
    assinatura.refresh_from_db()
    assert assinatura.estado == "cancelada"


def test_escrita_em_lote_nao_contorna_historico(assinatura):
    quantidade = assinatura.historico.count()
    with pytest.raises(ValidationError):
        Assinatura.objects.filter(pk=assinatura.pk).update(estado="cancelada")
    with pytest.raises(ValidationError):
        Assinatura.objects.bulk_update([assinatura], ["estado"])
    with pytest.raises(ValidationError):
        Assinatura.objects.bulk_create([assinatura])
    with pytest.raises(ValidationError):
        assinatura.itens.all().delete()
    assinatura.refresh_from_db()
    assert assinatura.estado == "teste"
    assert assinatura.historico.count() == quantidade


def test_save_sem_alteracao_nao_duplica_historico(assinatura):
    antes = assinatura.historico.count()
    assinatura.save()
    assert assinatura.historico.count() == antes


def test_cancelada_nao_volta_para_ativa_nem_teste(assinatura):
    cancelada = mudar_estado(assinatura=assinatura, novo_estado="cancelada")
    for destino in ("ativa", "teste", "suspensa"):
        with pytest.raises(ValidationError):
            mudar_estado(assinatura=cancelada, novo_estado=destino, manual=True)
    cancelada.refresh_from_db()
    assert cancelada.estado == "cancelada"


def test_ativa_nao_retorna_ao_trial(assinatura):
    ativa = confirmar_assinatura(assinatura=assinatura)
    with pytest.raises(ValidationError):
        mudar_estado(assinatura=ativa, novo_estado="teste")
    ativa.refresh_from_db()
    assert ativa.estado == "ativa"


def test_confirmacao_idempotente_sem_evento_extra(assinatura):
    atual = confirmar_assinatura(assinatura=assinatura)
    eventos = atual.historico.count()
    atual = confirmar_assinatura(assinatura=atual)
    assert atual.estado == "ativa"
    assert atual.historico.count() == eventos


def test_trial_expirado_bloqueia_acesso(assinatura):
    assert acesso_permitido(assinatura=assinatura)
    assinatura.fim_teste = assinatura.inicio
    assinatura.save()
    assinatura.refresh_from_db()
    assert not assinatura.em_periodo_teste()
    assert not acesso_permitido(assinatura=assinatura)


def test_cancelada_nao_muda_de_plano(assinatura, plano):
    cancelada = mudar_estado(assinatura=assinatura, novo_estado="cancelada")
    outro = Plano.objects.create(nome="Plano alternativo", preco_base=50)
    with pytest.raises(ValidationError):
        alterar_plano(assinatura=cancelada, plano=outro)
    cancelada.refresh_from_db()
    assert cancelada.plano_id == plano.pk


def test_alterar_plano_mid_assinatura_registra_plano_e_cobranca(assinatura):
    outro = Plano.objects.create(nome="Plano maior", preco_base=Decimal("300.00"))
    atual = alterar_plano(assinatura=assinatura, plano=outro)
    eventos = list(atual.historico.all())
    assert eventos[-1].tipo == "plano"
    assert eventos[-1].estado_anterior["estado"] == "teste"
    assert eventos[-1].estado_novo["estado"] == "teste"
    assert eventos[-1].estado_novo["valor_cobranca"] == "300.00"


@scenario("features/pagamentos_e_assinatura.feature", "Suspensão não exclui dados")
def test_bdd_suspensao():
    pass


@scenario("features/pagamentos_e_assinatura.feature", "Cancelamento preserva dados e histórico")
def test_bdd_cancelamento():
    pass


@scenario(
    "features/pagamentos_e_assinatura.feature",
    "Histórico de alterações de plano e assinatura é mantido",
)
def test_bdd_historico():
    pass


@given(
    "que existe uma organização com assinatura ativa e provedor de pagamento simulado configurado",
    target_fixture="ativa",
)
def assinatura_ativa(assinatura):
    Unidade.objects.create(organizacao=assinatura.organizacao, nome="Unidade sintética")
    return confirmar_assinatura(assinatura=assinatura)


@when("a assinatura é suspensa por inadimplência", target_fixture="alterada")
def suspender(ativa):
    return mudar_estado(assinatura=ativa, novo_estado="suspensa")


@when("a assinatura é cancelada", target_fixture="alterada")
def cancelar(ativa):
    return mudar_estado(assinatura=ativa, novo_estado="cancelada")


@then("o estado da assinatura muda para suspensa")
def conferir_suspensa(alterada):
    assert alterada.estado == "suspensa"


@then("nenhum dado da organização, unidades ou registros é excluído")
@then("os dados da organização permanecem íntegros e preservados")
def conferir_preservacao(alterada):
    assert Organizacao.objects.filter(pk=alterada.organizacao_id).exists()
    assert Unidade.objects.filter(organizacao=alterada.organizacao).count() == 1
    assert alterada.historico.count() == 4


@then("as restrições de acesso aplicadas seguem a configuração definida")
def conferir_acesso(alterada):
    assert not acesso_permitido(assinatura=alterada)
    alterada.plano.bloquear_acesso_suspensa = False
    alterada.plano.save()
    assert acesso_permitido(assinatura=alterada)


@then("o estado muda para cancelada com registro no histórico")
def conferir_cancelamento(alterada):
    assert alterada.estado == "cancelada"
    assert alterada.historico.last().estado_novo["estado"] == "cancelada"


@when("plano, assinatura ou cobrança sofrem alterações", target_fixture="eventos")
def alterar_comercial(ativa):
    inicio = ativa.historico.count()
    ativa.plano.preco_base = 120
    ativa.plano.save()
    ativa.valor_cobranca = 120
    ativa.save()
    mudar_estado(assinatura=ativa, novo_estado="suspensa")
    return list(ativa.historico.all())[inicio:]


@then("cada alteração é registrada no histórico com estado anterior e novo")
def conferir_eventos(eventos):
    assert [evento.tipo for evento in eventos] == ["plano", "cobranca", "assinatura"]
    assert all(evento.estado_anterior != evento.estado_novo for evento in eventos)
    assert all(evento.quando is not None for evento in eventos)
