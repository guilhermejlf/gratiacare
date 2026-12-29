"""Step definitions e testes unitários de sessões e registros de acesso."""

import pytest
from django.utils import timezone
from pytest_bdd import given, scenario, then, when
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.organizacoes.modelos import Organizacao
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_sessoes import RegistroAcesso, SessaoUsuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

EMAIL_SINTETICO = "sessao.sintetica@example.com"
SENHA_SINTETICA = "senha-sintetica-123"
URL_LOGIN = "/api/auth/login/"
URL_LOGOUT = "/api/auth/logout/"
URL_ME = "/api/auth/me/"
URL_SESSOES = "/api/auth/sessoes/"
URL_ADMIN_USUARIOS = "/api/usuarios/admin/usuarios/"


def criar_organizacao() -> Organizacao:
    return Organizacao.objects.create(documento="11222333000181", nome="Clínica Sintética")


def criar_usuario(email: str = EMAIL_SINTETICO, username: str = "usuario-sessoes") -> Usuario:
    return Usuario.objects.create_user(username=username, email=email, password=SENHA_SINTETICA)


def criar_contexto_usuario() -> dict:
    organizacao = criar_organizacao()
    usuario = criar_usuario()
    vinculo = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao,
        perfil="Recepcionista",
    )
    return {"organizacao": organizacao, "usuario": usuario, "vinculo": vinculo}


def autenticar_com_token(cliente: APIClient, token: str) -> dict:
    return {"HTTP_AUTHORIZATION": f"Token {token}"}


def realizar_login(cliente: APIClient, email: str = EMAIL_SINTETICO):
    return cliente.post(
        URL_LOGIN,
        {"email": email, "senha": SENHA_SINTETICA},
        HTTP_USER_AGENT="agente-sintetico-de-teste",
    )


@scenario("features/sessoes_e_acessos.feature", "Login válido cria sessão registrada")
def test_bdd_login_valido_cria_sessao_registrada():
    pass


@scenario("features/sessoes_e_acessos.feature", "Usuário consulta e encerra sessões")
def test_bdd_usuario_consulta_e_encerra_sessoes():
    pass


@scenario("features/sessoes_e_acessos.feature", "Sessão encerrada não autentica mais")
def test_bdd_sessao_encerrada_nao_autentica_mais():
    pass


@scenario("features/sessoes_e_acessos.feature", "Usuário desativado não consegue novos acessos")
def test_bdd_usuario_desativado_nao_consegue_novos_acessos():
    pass


@scenario(
    "features/sessoes_e_acessos.feature",
    "Acessos relevantes são registrados sem dados sensíveis",
)
def test_bdd_acessos_relevantes_registrados_sem_dados_sensiveis():
    pass


@given("que existe um usuário ativo com vínculo em uma organização", target_fixture="contexto")
def usuario_ativo_com_vinculo():
    return criar_contexto_usuario()


@when("ele realiza login com credenciais válidas", target_fixture="resposta_login")
def realizar_login_valido(contexto):
    cliente = APIClient()
    resposta = realizar_login(cliente)
    contexto["cliente"] = cliente
    contexto["resposta_login"] = resposta
    return resposta


@then("uma sessão é registrada com data e hora")
def sessao_registrada_com_data_hora(contexto, resposta_login):
    assert resposta_login.status_code == 200
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    assert sessao.criado_em is not None
    assert sessao.encerrada_em is None
    assert sessao.token is not None
    assert sessao.endereco_ip is not None
    assert sessao.agente_usuario == "agente-sintetico-de-teste"


@then("um registro de acesso de login é criado")
def registro_acesso_login_criado(contexto):
    registro = RegistroAcesso.objects.get(
        usuario=contexto["usuario"], evento=RegistroAcesso.Evento.LOGIN
    )
    assert registro.criado_em is not None
    assert registro.sessao is not None


@given("que um usuário possui sessões ativas", target_fixture="contexto")
def usuario_possui_sessoes_ativas():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    primeira = realizar_login(cliente)
    segunda = realizar_login(cliente)
    assert primeira.status_code == segunda.status_code == 200
    contexto["cliente"] = cliente
    contexto["token"] = segunda.json()["token"]
    return contexto


@when("ele consulta suas sessões", target_fixture="resposta_sessoes")
def consultar_sessoes(contexto):
    resposta = contexto["cliente"].get(
        URL_SESSOES,
        **autenticar_com_token(contexto["cliente"], contexto["token"]),
    )
    contexto["resposta_sessoes"] = resposta
    return resposta


@then("visualiza as sessões com identificação e data de criação")
def visualiza_sessoes_com_identificacao_e_data(contexto, resposta_sessoes):
    assert resposta_sessoes.status_code == 200
    dados = resposta_sessoes.json()
    assert len(dados) == 2
    assert all("criado_em" in item for item in dados)
    assert all("endereco_ip" in item for item in dados)
    assert all("agente_usuario" in item for item in dados)
    assert all("token" not in item for item in dados)


@then("pode encerrar uma sessão específica")
def pode_encerrar_sessao_especifica(contexto):
    sessao = SessaoUsuario.objects.filter(usuario=contexto["usuario"]).order_by("id").first()
    assert sessao is not None
    resposta = contexto["cliente"].post(
        f"{URL_SESSOES}{sessao.pk}/encerrar/",
        **autenticar_com_token(contexto["cliente"], contexto["token"]),
    )
    assert resposta.status_code == 204
    sessao.refresh_from_db()
    assert sessao.encerrada_em is not None


@given("que um usuário possui uma sessão ativa", target_fixture="contexto")
def usuario_possui_uma_sessao_ativa():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    resposta = realizar_login(cliente)
    assert resposta.status_code == 200
    contexto["cliente"] = cliente
    contexto["token"] = resposta.json()["token"]
    contexto["sessao"] = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    return contexto


@when("a sessão é encerrada")
def encerrar_a_sessao(contexto):
    credenciais = autenticar_com_token(contexto["cliente"], contexto["token"])
    resposta = contexto["cliente"].post(
        f"{URL_SESSOES}{contexto['sessao'].pk}/encerrar/", **credenciais
    )
    assert resposta.status_code == 204


@then("requisições com o token dessa sessão passam a ser negadas")
def requisicoes_com_token_passam_ser_negadas(contexto):
    credenciais = autenticar_com_token(contexto["cliente"], contexto["token"])
    resposta = contexto["cliente"].get(URL_ME, **credenciais)
    assert resposta.status_code in (401, 403)
    contexto["sessao"].refresh_from_db()
    assert contexto["sessao"].encerrada_em is not None


@given("que um usuário foi desativado pelo administrador", target_fixture="contexto")
def usuario_desativado_pelo_administrador():
    carregar_dados_iniciais()
    contexto = criar_contexto_usuario()
    administrador = Usuario.objects.create_user(
        username="administrador-sintetico",
        email="admin.sessoes@example.com",
        password=SENHA_SINTETICA,
    )
    VinculoOrganizacao.objects.create(
        usuario=administrador,
        organizacao=contexto["organizacao"],
        perfil="Administrador",
    )
    cliente_usuario = APIClient()
    resposta_login = realizar_login(cliente_usuario)
    assert resposta_login.status_code == 200
    contexto["token"] = resposta_login.json()["token"]

    cliente_admin = APIClient()
    cliente_admin.force_authenticate(user=administrador)
    resposta = cliente_admin.delete(
        URL_ADMIN_USUARIOS,
        {"usuario_id": contexto["usuario"].pk},
        format="json",
    )
    assert resposta.status_code == 200
    contexto["cliente"] = APIClient()
    return contexto


@when("ele tenta realizar login", target_fixture="resposta_login")
def tentar_realizar_login(contexto):
    resposta = realizar_login(contexto["cliente"])
    contexto["resposta_login"] = resposta
    return resposta


@then("a autenticação é negada")
def autenticacao_e_negada(resposta_login):
    assert resposta_login.status_code in (400, 401)
    assert "token" not in resposta_login.json()


@then("a autoria de seus registros anteriores é preservada")
def autoria_registros_anteriores_preservada(contexto):
    usuario = contexto["usuario"]
    assert RegistroAcesso.objects.filter(
        usuario=usuario, evento=RegistroAcesso.Evento.LOGIN
    ).exists()
    assert Usuario.objects.filter(pk=usuario.pk).exists()
    assert not SessaoUsuario.objects.filter(usuario=usuario, encerrada_em__isnull=True).exists()


@given("que um usuário realiza login e logout", target_fixture="contexto")
def usuario_realiza_login_e_logout():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    resposta_login = realizar_login(cliente)
    assert resposta_login.status_code == 200
    token = resposta_login.json()["token"]
    resposta_logout = cliente.post(URL_LOGOUT, **autenticar_com_token(cliente, token))
    assert resposta_logout.status_code == 204
    contexto["cliente"] = cliente
    return contexto


@when("os registros de acesso são consultados", target_fixture="registros")
def consultar_registros_acesso(contexto):
    return list(RegistroAcesso.objects.filter(usuario=contexto["usuario"]).order_by("criado_em"))


@then("constam evento, usuário e data e hora")
def registros_constam_evento_usuario_data_hora(contexto, registros):
    assert {registro.evento for registro in registros} == {
        RegistroAcesso.Evento.LOGIN,
        RegistroAcesso.Evento.LOGOUT,
    }
    assert all(registro.usuario == contexto["usuario"] for registro in registros)
    assert all(registro.criado_em is not None for registro in registros)


@then("não há senha ou dados sensíveis registrados")
def registros_nao_tem_senha_nem_dados_sensiveis(registros):
    campos = {campo.name for registro in registros for campo in registro._meta.fields}
    assert "senha" not in campos
    assert "password" not in campos
    assert "token" not in campos
    for registro in registros:
        valores = [str(valor) for valor in vars(registro).values()]
        assert all(SENHA_SINTETICA not in valor for valor in valores)


def test_login_cria_sessao_e_registro_com_identificacao_basica():
    contexto = criar_contexto_usuario()
    cliente = APIClient()

    resposta = realizar_login(cliente)

    assert resposta.status_code == 200
    token = Token.objects.get(key=resposta.json()["token"])
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"], token=token)
    assert sessao.criado_em is not None
    assert sessao.endereco_ip == "127.0.0.1"
    assert sessao.agente_usuario == "agente-sintetico-de-teste"
    registro = RegistroAcesso.objects.get(sessao=sessao, evento=RegistroAcesso.Evento.LOGIN)
    assert registro.endereco_ip == "127.0.0.1"
    assert registro.agente_usuario == "agente-sintetico-de-teste"


def test_logout_encerra_sessao_registra_evento_e_invalida_token():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    credenciais = autenticar_com_token(cliente, token)

    resposta = cliente.post(URL_LOGOUT, **credenciais)

    assert resposta.status_code == 204
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    assert sessao.encerrada_em is not None
    assert RegistroAcesso.objects.filter(
        sessao=sessao, evento=RegistroAcesso.Evento.LOGOUT
    ).exists()
    assert not Token.objects.filter(key=token).exists()
    assert cliente.get(URL_ME, **credenciais).status_code in (401, 403)


def test_encerrar_sessao_invalida_token_e_registra_evento():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    credenciais = autenticar_com_token(cliente, token)

    resposta = cliente.post(f"{URL_SESSOES}{sessao.pk}/encerrar/", **credenciais)

    assert resposta.status_code == 204
    sessao.refresh_from_db()
    assert sessao.encerrada_em is not None
    assert RegistroAcesso.objects.filter(
        sessao=sessao, evento=RegistroAcesso.Evento.SESSAO_ENCERRADA
    ).exists()
    assert not Token.objects.filter(key=token).exists()
    assert cliente.get(URL_ME, **credenciais).status_code in (401, 403)


def test_delete_encerra_sessao_especifica():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])

    resposta = cliente.delete(f"{URL_SESSOES}{sessao.pk}/", **autenticar_com_token(cliente, token))

    assert resposta.status_code == 204
    sessao.refresh_from_db()
    assert sessao.encerrada_em is not None


def test_listagem_mostra_somente_sessoes_do_proprio_usuario():
    criar_contexto_usuario()
    outro = criar_usuario("outra.sessao@example.com", "outro-usuario-sessao")
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    sessao_outro = SessaoUsuario.objects.create(usuario=outro)

    resposta = cliente.get(URL_SESSOES, **autenticar_com_token(cliente, token))

    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) == 1
    assert dados[0]["id"] != sessao_outro.pk
    assert set(dados[0]) == {
        "id",
        "criado_em",
        "encerrada_em",
        "ativa",
        "atual",
        "endereco_ip",
        "agente_usuario",
    }
    assert dados[0]["ativa"] is True
    assert dados[0]["atual"] is True


def test_usuario_nao_encerra_sessao_de_outro_usuario():
    contexto = criar_contexto_usuario()
    outro = criar_usuario("dono.sessao@example.com", "dono-outra-sessao")
    sessao_alheia = SessaoUsuario.objects.create(usuario=outro)
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]

    resposta = cliente.post(
        f"{URL_SESSOES}{sessao_alheia.pk}/encerrar/",
        **autenticar_com_token(cliente, token),
    )

    assert resposta.status_code == 404
    sessao_alheia.refresh_from_db()
    assert sessao_alheia.encerrada_em is None
    assert contexto["usuario"].pk != outro.pk


def test_desativacao_administrativa_encerra_sessoes_ativas_e_preserva_registros():
    carregar_dados_iniciais()
    contexto = criar_contexto_usuario()
    administrador = criar_usuario("admin.desativacao@example.com", "admin-desativacao")
    VinculoOrganizacao.objects.create(
        usuario=administrador,
        organizacao=contexto["organizacao"],
        perfil="Administrador",
    )
    cliente_usuario = APIClient()
    token = realizar_login(cliente_usuario).json()["token"]
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    cliente_admin = APIClient()
    cliente_admin.force_authenticate(user=administrador)

    resposta = cliente_admin.delete(
        URL_ADMIN_USUARIOS,
        {"usuario_id": contexto["usuario"].pk},
        format="json",
    )

    assert resposta.status_code == 200
    sessao.refresh_from_db()
    assert sessao.encerrada_em is not None
    assert not Token.objects.filter(key=token).exists()
    assert RegistroAcesso.objects.filter(
        usuario=contexto["usuario"], evento=RegistroAcesso.Evento.LOGIN
    ).exists()
    assert cliente_usuario.get(
        URL_ME, **autenticar_com_token(cliente_usuario, token)
    ).status_code in (401, 403)


def test_autenticacao_customizada_rejeita_token_de_sessao_encerrada_mesmo_existente():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    sessao.encerrada_em = timezone.now()
    sessao.save(update_fields=["encerrada_em"])

    resposta = cliente.get(URL_ME, **autenticar_com_token(cliente, token))

    assert resposta.status_code in (401, 403)
    assert Token.objects.filter(key=token).exists()


def test_registros_de_acesso_nao_possuem_campos_de_credenciais():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    resposta = realizar_login(cliente)
    assert resposta.status_code == 200

    registro = RegistroAcesso.objects.get(
        usuario=contexto["usuario"], evento=RegistroAcesso.Evento.LOGIN
    )
    campos = {campo.name for campo in registro._meta.fields}
    assert not {"senha", "password", "token", "credencial"} & campos
    assert SENHA_SINTETICA not in str(vars(registro))
