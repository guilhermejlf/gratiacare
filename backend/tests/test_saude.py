"""Testes do endpoint de saúde: unitário e cenários BDD."""

import pytest
from pytest_bdd import given, scenarios, then, when

scenarios("features/saude_do_sistema.feature")

pytestmark = pytest.mark.django_db


@given("que o backend está em execução", target_fixture="cliente")
def backend_em_execucao(client):
    return client


@when("eu consulto o endpoint de saúde", target_fixture="resposta")
def consultar_endpoint_saude(cliente):
    return cliente.get("/api/saude/")


@then("a resposta tem status 200")
def resposta_tem_status_200(resposta):
    assert resposta.status_code == 200


@then("o corpo informa que o serviço está disponível")
def corpo_informa_servico_disponivel(resposta):
    assert resposta.json()["status"] == "disponivel"


@then("o corpo confirma a conexão com o banco de dados")
def corpo_confirma_banco_conectado(resposta):
    assert resposta.json()["banco"] == "conectado"


def test_endpoint_saude_responde_status_e_banco(client):
    resposta = client.get("/api/saude/")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "disponivel", "banco": "conectado"}


def test_saude_publica_retorna_apenas_status_simples(client):
    resposta = client.get("/api/saude/", HTTP_AUTHORIZATION="Bearer token-sintetico-invalido")

    assert resposta.status_code == 200
    assert resposta["Content-Type"] == "application/json"
    assert resposta.json() == {"status": "disponivel", "banco": "conectado"}
    assert "WWW-Authenticate" not in resposta


@pytest.mark.parametrize("metodo", ["post", "put", "patch", "delete"])
def test_saude_rejeita_metodos_de_escrita(client, metodo):
    resposta = getattr(client, metodo)("/api/saude/")

    assert resposta.status_code == 405
    assert "GET" in resposta["Allow"]
    assert metodo.upper() not in resposta["Allow"]
    assert set(resposta.json()) == {"detail"}
