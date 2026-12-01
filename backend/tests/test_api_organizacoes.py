"""Testes HTTP dos endpoints de cadastro de organização.

Cobre em nível de API os cenários de `cadastro_organizacao.feature`:
cadastro público válido, cadastro administrativo, profissional autônomo
com CPF, documento inválido e documento duplicado.
"""

import pytest
from rest_framework.test import APIClient

from apps.comum.integracoes.notificacao import NotificacaoSimulada, obter_canal_notificacao
from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao, Unidade

pytestmark = pytest.mark.django_db

CNPJ_VALIDO = "11222333000181"
CPF_VALIDO = "52998224725"
EMAIL_RESPONSAVEL = "responsavel.sintetico@example.com"

URL_PUBLICA = "/api/organizacoes/cadastro-publico/"
URL_ADMIN = "/api/organizacoes/admin/"


@pytest.fixture(autouse=True)
def canal():
    notificacao = obter_canal_notificacao()
    assert isinstance(notificacao, NotificacaoSimulada)
    notificacao.envios.clear()
    return notificacao


def _payload(**sobrepostos):
    payload = {
        "natureza": "juridica",
        "documento": CNPJ_VALIDO,
        "nome": "Clínica Sintética",
        "nome_unidade": "Unidade Matriz",
        "nome_responsavel": "Responsável Sintético",
        "email_responsavel": EMAIL_RESPONSAVEL,
    }
    payload.update(sobrepostos)
    return payload


# --- Cadastro público válido ---


def test_cadastro_publico_valido_responde_201_com_identificadores(client):
    resposta = client.post(URL_PUBLICA, data=_payload(), content_type="application/json")

    assert resposta.status_code == 201
    corpo = resposta.json()
    organizacao = Organizacao.objects.get(documento=CNPJ_VALIDO)
    unidade = Unidade.objects.get(organizacao=organizacao)
    assert corpo == {"organizacao_id": organizacao.pk, "unidade_id": unidade.pk}
    assert "token" not in corpo and "token_convite" not in corpo


def test_cadastro_publico_cria_organizacao_unidade_responsavel_e_dispara_convite(client, canal):
    client.post(URL_PUBLICA, data=_payload(), content_type="application/json")

    organizacao = Organizacao.objects.get(documento=CNPJ_VALIDO)
    assert Unidade.objects.get(organizacao=organizacao).nome == "Unidade Matriz"
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)
    assert contato.email == EMAIL_RESPONSAVEL
    assert len(canal.envios) == 1
    assert canal.envios[0].destinatario == EMAIL_RESPONSAVEL


def test_responsavel_nao_tem_acesso_administrativo_antes_de_validar(client):
    client.post(URL_PUBLICA, data=_payload(), content_type="application/json")

    contato = ContatoOrganizacao.objects.get()
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO


# --- Cadastro administrativo ---


def test_cadastro_administrativo_responde_201(client):
    resposta = client.post(URL_ADMIN, data=_payload(), content_type="application/json")

    assert resposta.status_code == 201
    organizacao = Organizacao.objects.get(documento=CNPJ_VALIDO)
    assert Unidade.objects.filter(organizacao=organizacao).count() == 1
    assert ContatoOrganizacao.objects.filter(organizacao=organizacao).count() == 1


# --- Profissional autônomo ---


def test_cadastro_autonomo_com_cpf_responde_201(client):
    resposta = client.post(
        URL_PUBLICA,
        data=_payload(natureza="autonomo", documento=CPF_VALIDO),
        content_type="application/json",
    )

    assert resposta.status_code == 201
    organizacao = Organizacao.objects.get(documento=CPF_VALIDO)
    assert organizacao.natureza == Organizacao.NaturezaContratual.AUTONOMO


# --- Erros de validação ---


def test_documento_invalido_responde_400_com_erro_no_campo(client):
    resposta = client.post(
        URL_PUBLICA,
        data=_payload(documento="11222333000100"),
        content_type="application/json",
    )

    assert resposta.status_code == 400
    assert "documento" in resposta.json()
    assert Organizacao.objects.count() == 0


def test_campos_obrigatorios_ausentes_respondem_400_por_campo(client):
    resposta = client.post(URL_PUBLICA, data={}, content_type="application/json")

    assert resposta.status_code == 400
    erros = resposta.json()
    for campo in ("documento", "nome", "nome_unidade", "nome_responsavel", "email_responsavel"):
        assert campo in erros
    assert Organizacao.objects.count() == 0


def test_documento_duplicado_responde_400(client):
    Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clínica Já Cadastrada")

    resposta = client.post(URL_PUBLICA, data=_payload(), content_type="application/json")

    assert resposta.status_code == 400
    assert "documento" in resposta.json()
    assert Organizacao.objects.count() == 1


@pytest.mark.parametrize("url", [URL_PUBLICA, URL_ADMIN])
def test_documento_invalido_e_duplicado_via_api_client(url):
    cliente = APIClient()
    invalido = cliente.post(url, _payload(documento="11222333000100"), format="json")
    assert invalido.status_code == 400
    assert invalido.json()["documento"]
    assert not Organizacao.objects.exists()

    primeiro = cliente.post(url, _payload(), format="json")
    assert primeiro.status_code == 201
    duplicado = cliente.post(url, _payload(), format="json")
    assert duplicado.status_code == 400
    assert duplicado.json()["documento"]
    assert Organizacao.objects.count() == 1
    assert Unidade.objects.count() == 1
    assert ContatoOrganizacao.objects.count() == 1


@pytest.mark.parametrize("url", [URL_PUBLICA, URL_ADMIN])
def test_resposta_minima_sem_dados_do_responsavel_ou_token(url, canal):
    resposta = APIClient().post(url, _payload(), format="json")

    assert resposta.status_code == 201
    organizacao = Organizacao.objects.get(documento=CNPJ_VALIDO)
    unidade = Unidade.objects.get(organizacao=organizacao)
    assert resposta.json() == {"organizacao_id": organizacao.pk, "unidade_id": unidade.pk}
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO
    assert len(canal.envios) == 1
    assert canal.envios[0].destinatario == EMAIL_RESPONSAVEL


@pytest.mark.parametrize("url", [URL_PUBLICA, URL_ADMIN])
def test_payload_sem_responsavel_rejeitado_sem_efeitos(url, canal):
    payload = _payload()
    del payload["nome_responsavel"]
    del payload["email_responsavel"]
    resposta = APIClient().post(url, payload, format="json")

    assert resposta.status_code == 400
    assert set(resposta.json()) == {"nome_responsavel", "email_responsavel"}
    assert all(resposta.json().values())
    assert not Organizacao.objects.exists()
    assert not Unidade.objects.exists()
    assert not ContatoOrganizacao.objects.exists()
    assert not canal.envios


@pytest.mark.parametrize("url", [URL_PUBLICA, URL_ADMIN])
def test_email_responsavel_invalido_rejeitado_sem_refletir_dado(url, canal):
    resposta = APIClient().post(url, _payload(email_responsavel="email-invalido"), format="json")

    assert resposta.status_code == 400
    assert set(resposta.json()) == {"email_responsavel"}
    assert resposta.json()["email_responsavel"]
    assert "email-invalido" not in resposta.content.decode()
    assert not Organizacao.objects.exists()
    assert not canal.envios


@pytest.mark.parametrize("url", [URL_PUBLICA, URL_ADMIN])
@pytest.mark.parametrize("metodo", ["get", "put", "patch", "delete"])
def test_metodo_nao_permitido_nao_cadastra(url, metodo, canal):
    resposta = getattr(APIClient(), metodo)(url, {}, format="json")

    assert resposta.status_code == 405
    assert resposta.json()["detail"]
    assert not Organizacao.objects.exists()
    assert not canal.envios
