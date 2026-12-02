"""Limites comerciais, registro tenant e integração de inclusão de unidades."""

from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from pytest_bdd import given, scenario, then, when

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.organizacoes.modelos_planos import Assinatura, Plano
from apps.organizacoes.modelos_uso import RegistroUso
from apps.organizacoes.servicos import cadastrar_unidade
from apps.organizacoes.servicos_limites import verificar_inclusao

pytestmark = pytest.mark.django_db


@pytest.fixture
def contrato():
    organizacao = Organizacao.objects.create(documento="11222333000181", nome="Clínica Sintética")
    plano = Plano.objects.create(
        nome="Plano sintético",
        preco_base="100.00",
        limite_unidades=2,
        limite_profissionais=2,
        limite_usuarios=2,
    )
    Assinatura.objects.create(organizacao=organizacao, plano=plano)
    return organizacao, plano


@pytest.mark.parametrize("quantidade", [1, 2])
def test_dentro_e_no_limite(contrato, quantidade):
    organizacao, _ = contrato
    for indice in range(quantidade):
        cadastrar_unidade(organizacao=organizacao, nome=f"Unidade {indice}")
    uso = RegistroUso.objects.filter(organizacao=organizacao).last()
    assert uso.quantidade == quantidade
    assert uso.recurso == "unidade"
    assert uso.quando is not None
    assert not uso.alerta
    assert Unidade.objects.filter(organizacao=organizacao).count() == quantidade


@pytest.mark.parametrize("politica", ["bloquear", "alertar"])
def test_acima_do_limite(contrato, politica):
    organizacao, plano = contrato
    plano.politica_limite = politica
    plano.save()
    for indice in range(2):
        cadastrar_unidade(organizacao=organizacao, nome=f"Unidade {indice}")
    if politica == "bloquear":
        with pytest.raises(ValidationError, match="Limite contratado"):
            cadastrar_unidade(organizacao=organizacao, nome="Excedente")
        assert Unidade.objects.filter(organizacao=organizacao).count() == 2
        assert RegistroUso.objects.filter(organizacao=organizacao).count() == 2
    else:
        cadastrar_unidade(organizacao=organizacao, nome="Excedente")
        uso = RegistroUso.objects.filter(organizacao=organizacao).last()
        assert uso.quantidade == 3
        assert uso.alerta
        assert Unidade.objects.filter(organizacao=organizacao).count() == 3


@pytest.mark.parametrize("recurso", ["profissional", "usuario"])
def test_servico_e_politica_reconfigurada(contrato, recurso):
    organizacao, plano = contrato
    uso = verificar_inclusao(organizacao=organizacao, recurso=recurso, quantidade=2)
    assert uso.quantidade == 2
    with pytest.raises(ValidationError):
        verificar_inclusao(organizacao=organizacao, recurso=recurso)
    plano.politica_limite = "alertar"
    plano.save()
    assert verificar_inclusao(organizacao=organizacao, recurso=recurso).alerta
    plano.politica_limite = "bloquear"
    plano.save()
    with pytest.raises(ValidationError):
        verificar_inclusao(organizacao=organizacao, recurso=recurso)


def test_contagem_real_isolamento_e_ilimitado(contrato):
    organizacao, plano = contrato
    outra = Organizacao.objects.create(documento="11444777000161", nome="Outra sintética")
    Unidade.objects.create(organizacao=outra, nome="Outra")
    Unidade.objects.create(organizacao=organizacao, nome="Legada")
    cadastrar_unidade(organizacao=organizacao, nome="Segunda")
    assert RegistroUso.objects.get(organizacao=organizacao).quantidade == 2
    assert not RegistroUso.objects.filter(organizacao=outra).exists()
    plano.limite_unidades = None
    plano.save()
    cadastrar_unidade(organizacao=organizacao, nome="Terceira")
    assert not RegistroUso.objects.filter(organizacao=organizacao).last().alerta


def test_rollback_na_transacao_do_modulo(contrato):
    organizacao, _ = contrato
    with pytest.raises(ValueError), transaction.atomic():
        cadastrar_unidade(organizacao=organizacao, nome="Revertida")
        raise ValueError("Falha sintética")
    assert not RegistroUso.objects.filter(organizacao=organizacao).exists()
    assert not Unidade.objects.filter(organizacao=organizacao).exists()


@pytest.mark.parametrize("quantidade", [0, -1, 1.5, True])
def test_quantidade_invalida(contrato, quantidade):
    with pytest.raises(ValidationError):
        verificar_inclusao(organizacao=contrato[0], recurso="usuario", quantidade=quantidade)
    assert not RegistroUso.objects.filter(organizacao=contrato[0]).exists()


def test_assinatura_inativa_nao_autoriza(contrato):
    organizacao, _ = contrato
    assinatura = Assinatura.objects.get(organizacao=organizacao)
    assinatura.estado = Assinatura.Estado.SUSPENSA
    assinatura.save()
    with pytest.raises(ValidationError, match="assinatura ativa"):
        cadastrar_unidade(organizacao=organizacao, nome="Bloqueada")
    assert not RegistroUso.objects.filter(organizacao=organizacao).exists()


def test_sem_assinatura_registra_sem_limite():
    organizacao = Organizacao.objects.create(documento="11222333000181", nome="Legada sintética")
    cadastrar_unidade(organizacao=organizacao, nome="Livre")
    uso = RegistroUso.objects.get(organizacao=organizacao)
    assert uso.quantidade == 1
    assert not uso.alerta


def test_trial_vencido_nao_autoriza():
    organizacao = Organizacao.objects.create(documento="11222333000181", nome="Trial sintético")
    plano = Plano.objects.create(
        nome="Plano trial", preco_base="10.00", limite_unidades=5, dias_teste=1
    )
    Assinatura.objects.create(
        organizacao=organizacao,
        plano=plano,
        estado=Assinatura.Estado.TESTE,
        inicio=timezone.localdate() - timedelta(days=10),
    )
    with pytest.raises(ValidationError, match="assinatura ativa"):
        cadastrar_unidade(organizacao=organizacao, nome="Fora do trial")
    assert not Unidade.objects.filter(organizacao=organizacao).exists()


def test_suspensa_com_politica_alertar_ainda_nega(contrato):
    organizacao, plano = contrato
    plano.politica_limite = "alertar"
    plano.save()
    assinatura = Assinatura.objects.get(organizacao=organizacao)
    assinatura.estado = Assinatura.Estado.SUSPENSA
    assinatura.save()
    with pytest.raises(ValidationError, match="assinatura ativa"):
        cadastrar_unidade(organizacao=organizacao, nome="Suspensa")
    assert not RegistroUso.objects.filter(organizacao=organizacao).exists()


def test_limite_none_ilimitado_sem_alerta(contrato):
    organizacao, plano = contrato
    plano.limite_profissionais = None
    plano.save()
    for esperado in (1, 2, 3):
        uso = verificar_inclusao(organizacao=organizacao, recurso="profissional")
        assert uso.quantidade == esperado
        assert not uso.alerta


def test_politica_alertar_registra_cada_excedente(contrato):
    organizacao, plano = contrato
    plano.politica_limite = "alertar"
    plano.save()
    verificar_inclusao(organizacao=organizacao, recurso="usuario", quantidade=2)
    for total in (3, 4):
        uso = verificar_inclusao(organizacao=organizacao, recurso="usuario")
        assert uso.quantidade == total
        assert uso.alerta
    alertas = RegistroUso.objects.filter(organizacao=organizacao, recurso="usuario", alerta=True)
    assert alertas.count() == 2


@scenario("features/planos_e_limites.feature", "Inclusão dentro do limite é permitida")
def test_bdd_dentro():
    pass


@scenario(
    "features/planos_e_limites.feature", "Inclusão acima do limite é bloqueada conforme política"
)
def test_bdd_acima():
    pass


@given("que uma organização assina um plano com limite de 2 unidades", target_fixture="contexto")
def organizacao_contratante(contrato):
    return {"organizacao": contrato[0]}


@given("a organização possui 1 unidade")
def primeira_unidade(contexto):
    Unidade.objects.create(organizacao=contexto["organizacao"], nome="Primeira")


@given("a organização já possui 2 unidades")
def duas_unidades(contexto):
    primeira_unidade(contexto)
    Unidade.objects.create(organizacao=contexto["organizacao"], nome="Segunda")


@when("ela inclui uma segunda unidade")
def incluir_segunda(contexto):
    cadastrar_unidade(organizacao=contexto["organizacao"], nome="Segunda")


@when("ela tenta incluir uma terceira unidade")
def incluir_terceira(contexto):
    with pytest.raises(ValidationError):
        cadastrar_unidade(organizacao=contexto["organizacao"], nome="Terceira")


@then("a inclusão é permitida e a utilização é registrada")
def inclusao_registrada(contexto):
    assert Unidade.objects.filter(organizacao=contexto["organizacao"]).count() == 2
    assert RegistroUso.objects.get(organizacao=contexto["organizacao"]).quantidade == 2


@then("a inclusão é bloqueada ou sinalizada conforme a política comercial configurada")
def inclusao_bloqueada(contexto):
    assert Unidade.objects.filter(organizacao=contexto["organizacao"]).count() == 2
    assert not RegistroUso.objects.filter(organizacao=contexto["organizacao"]).exists()
