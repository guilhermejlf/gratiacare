"""Testes de CORS do endpoint de saúde.

Prova que origens listadas em ``CORS_ALLOWED_ORIGINS`` recebem o cabeçalho
``Access-Control-Allow-Origin`` e que origens não listadas não recebem.
"""

import pytest

ORIGEM_PERMITIDA = "http://localhost:5173"
ORIGEM_NAO_PERMITIDA = "http://origem-nao-autorizada.example"


@pytest.fixture
def cors_configurado(settings):
    settings.CORS_ALLOWED_ORIGINS = [ORIGEM_PERMITIDA]
    return settings


@pytest.mark.django_db
def test_origem_permitida_recebe_cabecalho_cors(client, cors_configurado):
    resposta = client.get("/api/saude/", HTTP_ORIGIN=ORIGEM_PERMITIDA)

    assert resposta.status_code == 200
    assert resposta["Access-Control-Allow-Origin"] == ORIGEM_PERMITIDA


@pytest.mark.django_db
def test_origem_nao_permitida_nao_recebe_cabecalho_cors(client, cors_configurado):
    resposta = client.get("/api/saude/", HTTP_ORIGIN=ORIGEM_NAO_PERMITIDA)

    assert resposta.status_code == 200
    assert "Access-Control-Allow-Origin" not in resposta


@pytest.mark.django_db
def test_requisicao_sem_origem_nao_recebe_cabecalho_cors(client, cors_configurado):
    resposta = client.get("/api/saude/")

    assert resposta.status_code == 200
    assert "Access-Control-Allow-Origin" not in resposta


@pytest.mark.django_db
def test_preflight_de_origem_permitida_recebe_cabecalho_cors(client, cors_configurado):
    resposta = client.options(
        "/api/saude/",
        HTTP_ORIGIN=ORIGEM_PERMITIDA,
        HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
    )

    assert resposta.status_code == 200
    assert resposta["Access-Control-Allow-Origin"] == ORIGEM_PERMITIDA


@pytest.mark.django_db
def test_sem_origens_configuradas_nenhuma_origem_recebe_cabecalho(client, settings):
    settings.CORS_ALLOWED_ORIGINS = []

    resposta = client.get("/api/saude/", HTTP_ORIGIN=ORIGEM_PERMITIDA)

    assert resposta.status_code == 200
    assert "Access-Control-Allow-Origin" not in resposta
