"""Step definitions dos cenários de login e testes de autenticação."""

import pytest
from pytest_bdd import given as bdd_given
from pytest_bdd import scenario, then, when
from rest_framework.authtoken.models import Token

from apps.usuarios.modelos import Usuario

EMAIL_SINTETICO = "usuario.sintetico@example.com"
SENHA_SINTETICA = "senha-sintetica-123"

pytestmark = pytest.mark.django_db


@scenario("features/login.feature", "Login válido autentica o usuário")
def test_login_valido_autentica_usuario():
    pass


@scenario("features/login.feature", "Credenciais inválidas são rejeitadas")
def test_credenciais_invalidas_rejeitadas():
    pass


@scenario("features/login.feature", "Endpoint de sessão exige autenticação")
def test_sessao_exige_autenticacao():
    pass


@bdd_given("que existe um usuário ativo com e-mail e senha cadastrados", target_fixture="usuario")
def usuario_ativo_com_credenciais(db):
    return Usuario.objects.create_user(
        username="usuario-sintetico",
        email=EMAIL_SINTETICO,
        password=SENHA_SINTETICA,
    )


@bdd_given("que existe um usuário ativo cadastrado", target_fixture="usuario")
def usuario_ativo(db):
    return Usuario.objects.create_user(
        username="usuario-sintetico",
        email=EMAIL_SINTETICO,
        password=SENHA_SINTETICA,
    )


@when("ele envia credenciais válidas para o endpoint de login", target_fixture="resposta")
def enviar_credenciais_validas(client, usuario):
    return client.post(
        "/api/auth/login/",
        {"email": EMAIL_SINTETICO, "senha": SENHA_SINTETICA},
    )


@when("ele envia senha incorreta para o endpoint de login", target_fixture="resposta")
def enviar_senha_incorreta(client, usuario):
    return client.post(
        "/api/auth/login/",
        {"email": EMAIL_SINTETICO, "senha": "senha-errada"},
    )


@when("uma requisição sem token consulta o endpoint de sessão", target_fixture="resposta")
def consultar_sessao_sem_token(client):
    return client.get("/api/auth/me/")


@then("recebe um token de acesso", target_fixture="token")
def recebe_token(resposta):
    assert resposta.status_code == 200
    token = resposta.json()["token"]
    assert token
    return token


@then("consegue consultar seus dados básicos no endpoint de sessão")
def consulta_dados_basicos(client, token):
    resposta = client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Token {token}")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["email"] == EMAIL_SINTETICO
    assert "senha" not in dados and "password" not in dados


@then("a autenticação é rejeitada com erro 400 ou 401")
def autenticacao_rejeitada(resposta):
    assert resposta.status_code in (400, 401)


@then("nenhum token é emitido")
def nenhum_token_emitido(resposta):
    assert "token" not in resposta.json()


@then("o acesso é negado")
def acesso_negado(resposta):
    assert resposta.status_code in (401, 403)


def test_login_valido_retorna_token(client, usuario):
    resposta = client.post(
        "/api/auth/login/",
        {"email": EMAIL_SINTETICO, "senha": SENHA_SINTETICA},
    )

    assert resposta.status_code == 200
    token = resposta.json()["token"]
    assert Token.objects.get(key=token).user == usuario


def test_login_email_inexistente_retorna_erro_sem_token(client):
    resposta = client.post(
        "/api/auth/login/",
        {"email": "inexistente@example.com", "senha": SENHA_SINTETICA},
    )

    assert resposta.status_code in (400, 401)
    assert "token" not in resposta.json()


def test_login_payload_incompleto_retorna_400(client, usuario):
    resposta = client.post("/api/auth/login/", {"email": EMAIL_SINTETICO})

    assert resposta.status_code == 400
    assert "token" not in resposta.json()


def test_me_com_token_retorna_dados_minimos(client, usuario):
    token = Token.objects.create(user=usuario)

    resposta = client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Token {token.key}")

    assert resposta.status_code == 200
    dados = resposta.json()
    assert set(dados) <= {"id", "email", "nome"}
    assert dados["id"] == usuario.id
    assert dados["email"] == EMAIL_SINTETICO


def test_me_sem_token_retorna_401_ou_403(client):
    resposta = client.get("/api/auth/me/")

    assert resposta.status_code in (401, 403)


def test_logout_invalida_token(client, usuario):
    token = Token.objects.create(user=usuario)
    credenciais = {"HTTP_AUTHORIZATION": f"Token {token.key}"}

    resposta = client.post("/api/auth/logout/", **credenciais)

    assert resposta.status_code in (200, 204)
    assert not Token.objects.filter(key=token.key).exists()

    resposta_me = client.get("/api/auth/me/", **credenciais)
    assert resposta_me.status_code in (401, 403)


def test_logout_sem_token_retorna_401_ou_403(client):
    resposta = client.post("/api/auth/logout/")

    assert resposta.status_code in (401, 403)


def test_usuario_inativo_nao_autentica(client):
    usuario = Usuario.objects.create_user(
        username="usuario-inativo",
        email="inativo.sintetico@example.com",
        password=SENHA_SINTETICA,
        is_active=False,
    )

    resposta = client.post(
        "/api/auth/login/",
        {"email": "inativo.sintetico@example.com", "senha": SENHA_SINTETICA},
    )

    assert resposta.status_code in (400, 401)
    assert "token" not in resposta.json()
    assert not Token.objects.filter(user=usuario).exists()


@pytest.mark.parametrize(
    "dados",
    [{}, {"senha": SENHA_SINTETICA}, {"email": ""}, {"email": EMAIL_SINTETICO, "senha": ""}],
)
def test_qa_login_campos_obrigatorios(client, dados):
    resposta = client.post("/api/auth/login/", dados)

    assert resposta.status_code == 400
    assert "token" not in resposta.json()
    assert not Token.objects.exists()


def test_qa_login_nao_revela_existencia_email_nem_senha(client, usuario, caplog):
    respostas = [
        client.post("/api/auth/login/", {"email": email, "senha": SENHA_SINTETICA + "-errada"})
        for email in (EMAIL_SINTETICO, "ausente.sintetico@example.com")
    ]

    assert respostas[0].status_code == respostas[1].status_code == 400
    assert respostas[0].json() == respostas[1].json() == {"detalhe": "Credenciais inválidas."}
    assert SENHA_SINTETICA not in caplog.text
    assert all(SENHA_SINTETICA not in resposta.content.decode() for resposta in respostas)
    assert not Token.objects.exists()


def test_qa_me_token_inexistente(client):
    resposta = client.get("/api/auth/me/", HTTP_AUTHORIZATION="Token " + "0" * 40)

    assert resposta.status_code in (401, 403)
    assert "token" not in resposta.json()


def test_qa_sessao_minima_e_token_renovado_apos_logout(client, usuario, caplog):
    dados = {"email": EMAIL_SINTETICO, "senha": SENHA_SINTETICA}
    resposta = client.post("/api/auth/login/", dados)
    assert resposta.status_code == 200
    assert set(resposta.json()) == {"token"}
    primeiro = resposta.json()["token"]
    assert len(primeiro) == 40
    assert int(primeiro, 16) >= 0
    credenciais = {"HTTP_AUTHORIZATION": f"Token {primeiro}"}
    sessao = client.get("/api/auth/me/", **credenciais)
    assert sessao.status_code == 200
    assert sessao.json() == {"id": usuario.id, "email": EMAIL_SINTETICO, "nome": usuario.username}
    assert client.post("/api/auth/logout/", **credenciais).status_code == 204
    nova_resposta = client.post("/api/auth/login/", dados)
    assert nova_resposta.status_code == 200
    assert nova_resposta.json()["token"] != primeiro
    assert client.get("/api/auth/me/", **credenciais).status_code in (401, 403)
    assert SENHA_SINTETICA not in caplog.text
    assert SENHA_SINTETICA not in resposta.content.decode()
    assert SENHA_SINTETICA not in sessao.content.decode()


@pytest.fixture()
def usuario(db):
    return Usuario.objects.create_user(
        username="usuario-sintetico",
        email=EMAIL_SINTETICO,
        password=SENHA_SINTETICA,
    )
