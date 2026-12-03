"""Testes da API administrativa de usuários, vínculos, perfis e permissões."""

import pytest
from django.contrib.admin.models import ADDITION, LogEntry
from django.contrib.contenttypes.models import ContentType
from pytest_bdd import given, scenario, then, when
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.organizacoes.modelos import Organizacao
from apps.usuarios.autorizacao import usuario_pode
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_permissoes import (
    Perfil,
    PermissaoIndividual,
    permissoes_efetivas,
    resolver_perfil,
)
from apps.usuarios.modelos_vinculos import VinculoOrganizacao
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

CNPJ_SINTETICO = "11222333000181"
URL_USUARIOS = "/api/usuarios/admin/usuarios/"
URL_VINCULOS = "/api/usuarios/admin/vinculos/"
URL_PERFIS = "/api/usuarios/admin/perfis/"
URL_PERMISSOES = "/api/usuarios/admin/permissoes-individuais/"
SENHA_SINTETICA = "senha-sintetica-123"


@pytest.fixture()
def cliente_api():
    return APIClient()


def criar_organizacao(nome: str = "Clínica Sintética") -> Organizacao:
    return Organizacao.objects.create(documento=CNPJ_SINTETICO, nome=nome)


def criar_usuario(email: str, username: str, senha: str = SENHA_SINTETICA) -> Usuario:
    return Usuario.objects.create_user(username=username, email=email, password=senha)


def criar_vinculo(
    organizacao: Organizacao,
    email: str,
    username: str,
    perfil: str,
) -> VinculoOrganizacao:
    usuario = criar_usuario(email, username)
    return VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao,
        perfil=perfil,
    )


def criar_administrador() -> dict:
    """Contexto sintético com vínculo Administrador e permissões de usuários."""
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    administrador = criar_usuario("admin.sintetico@example.com", "usuario-admin")
    vinculo_admin = VinculoOrganizacao.objects.create(
        usuario=administrador,
        organizacao=organizacao,
        perfil="Administrador",
    )
    return {
        "organizacao": organizacao,
        "administrador": administrador,
        "vinculo_admin": vinculo_admin,
    }


def autenticar_administrador(cliente_api: APIClient, contexto: dict) -> None:
    cliente_api.force_authenticate(user=contexto["administrador"])


def payload_usuario(email: str = "novo.sintetico@example.com") -> dict:
    return {
        "email": email,
        "nome": "Usuário Sintético",
        "senha": SENHA_SINTETICA,
        "perfil": "Recepcionista",
        "configuracoes": {"notificacoes": {"email": True}},
    }


# --- BDD: cadastro por usuário autorizado ---


@scenario(
    "features/usuarios_e_vinculos.feature",
    "Usuário autorizado cadastra novo usuário na organização",
)
def test_bdd_api_cadastro_com_vinculo():
    pass


@given("que existe uma organização ativa com um usuário autorizado", target_fixture="contexto")
def organizacao_ativa_com_autorizado_api(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    return contexto


@when(
    "o usuário autorizado cadastra um novo usuário com vínculo na organização",
    target_fixture="resposta_cadastro",
)
def cadastrar_usuario_pela_api(cliente_api, contexto):
    resposta = cliente_api.post(URL_USUARIOS, payload_usuario(), format="json")
    contexto["payload_cadastro"] = payload_usuario()
    return resposta


@then("o usuário é criado com vínculo ativo naquela organização")
def usuario_criado_com_vinculo_ativo_api(resposta_cadastro, contexto):
    assert resposta_cadastro.status_code == 201
    dados = resposta_cadastro.json()
    usuario = Usuario.objects.get(pk=dados["usuario_id"])
    vinculo = VinculoOrganizacao.objects.get(pk=dados["vinculo_id"])
    assert usuario.is_active is True
    assert vinculo.usuario == usuario
    assert vinculo.organizacao == contexto["organizacao"]
    assert vinculo.estado == VinculoOrganizacao.Estado.ATIVO


@then("o vínculo possui perfil e configurações próprios")
def vinculo_possui_perfil_e_configuracoes_api(resposta_cadastro):
    vinculo = VinculoOrganizacao.objects.get(pk=resposta_cadastro.json()["vinculo_id"])
    assert vinculo.perfil == "Recepcionista"
    assert vinculo.configuracoes == {"notificacoes": {"email": True}}


# --- BDD: criação de perfil personalizado pela API ---


@scenario("features/perfis_e_permissoes.feature", "Administrador cria perfil personalizado")
def test_bdd_api_perfil_personalizado():
    pass


@given("que um administrador está autenticado na organização", target_fixture="contexto")
def administrador_autenticado_api(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    return contexto


@when(
    "ele cria um perfil personalizado com permissões selecionadas",
    target_fixture="resposta_perfil",
)
def criar_perfil_personalizado_pela_api(cliente_api):
    return cliente_api.post(
        URL_PERFIS,
        {
            "nome": "Auxiliar de Recepção",
            "permissoes": ["recepcao.visualizar", "recepcao.cadastrar"],
        },
        format="json",
    )


@then("o perfil é registrado na organização")
def perfil_registrado_na_organizacao_api(resposta_perfil, contexto):
    assert resposta_perfil.status_code == 201
    perfil = Perfil.objects.get(pk=resposta_perfil.json()["perfil_id"])
    assert perfil.organizacao == contexto["organizacao"]
    assert perfil.tipo == Perfil.Tipo.PERSONALIZADO
    assert perfil.codigos_permissoes() == {"recepcao.visualizar", "recepcao.cadastrar"}


@then("pode ser atribuído a vínculos de usuários")
def perfil_atribuivel_a_vinculos_api(resposta_perfil, contexto):
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "auxiliar.api@example.com",
        "usuario-auxiliar-api",
        perfil="Auxiliar de Recepção",
    )
    perfil = Perfil.objects.get(pk=resposta_perfil.json()["perfil_id"])
    assert resolver_perfil(vinculo) == perfil
    assert permissoes_efetivas(vinculo) == {"recepcao.visualizar", "recepcao.cadastrar"}


# --- BDD: restrição obrigatória rejeitada pela API ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Perfil personalizado não contorna restrições obrigatórias",
)
def test_bdd_api_restricao_obrigatoria_rejeitada():
    pass


@given(
    "que existe uma restrição obrigatória de segurança na plataforma",
    target_fixture="contexto",
)
def restricao_obrigatoria_com_admin_api(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    return contexto


@when("um administrador tenta criar perfil personalizado que a viole", target_fixture="resposta")
def tentar_perfil_violador_pela_api(cliente_api):
    return cliente_api.post(
        URL_PERFIS,
        {"nome": "Perfil Invasor", "permissoes": ["plataforma.administrar"]},
        format="json",
    )


@then("a operação é rejeitada ou a restrição prevalece no uso")
def restricao_obrigatoria_rejeitada_api(resposta, contexto):
    assert resposta.status_code == 400
    assert "permissoes" in resposta.json()
    assert not Perfil.objects.filter(
        nome="Perfil Invasor",
        organizacao=contexto["organizacao"],
    ).exists()


# --- BDD: desativação de vínculo preserva histórico ---


@scenario("features/usuarios_e_vinculos.feature", "Desativação de vínculo preserva histórico")
def test_bdd_api_desativacao_vinculo_preserva_historico():
    pass


@given("que um usuário realizou operações registradas na organização", target_fixture="contexto")
def usuario_com_operacoes_registradas_api(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "operador.api@example.com",
        "usuario-operador-api",
        perfil="Recepcionista",
    )
    registro = LogEntry.objects.create(
        user=vinculo.usuario,
        content_type_id=ContentType.objects.get_for_model(Organizacao).pk,
        object_id=contexto["organizacao"].pk,
        object_repr=contexto["organizacao"].nome,
        action_flag=ADDITION,
        change_message="Operação sintética registrada em teste.",
    )
    contexto.update({"vinculo": vinculo, "registro": registro})
    return contexto


@when("seu vínculo é desativado")
def desativar_vinculo_pela_api(cliente_api, contexto):
    contexto["criado_em_original"] = contexto["vinculo"].criado_em
    contexto["resposta_desativacao"] = cliente_api.post(
        URL_VINCULOS,
        {"vinculo_id": contexto["vinculo"].pk, "acao": "desativar"},
        format="json",
    )


@then("o histórico de autoria das operações anteriores é preservado")
def historico_de_autoria_preservado_api(contexto):
    assert contexto["resposta_desativacao"].status_code == 200
    vinculo = VinculoOrganizacao.objects.get(pk=contexto["vinculo"].pk)
    assert vinculo.criado_em == contexto["criado_em_original"]
    assert vinculo.estado == VinculoOrganizacao.Estado.INATIVO
    assert LogEntry.objects.filter(pk=contexto["registro"].pk, user=vinculo.usuario).exists()


@then("o usuário não consegue mais operar naquela organização")
def usuario_nao_opera_mais_na_organizacao_api(contexto):
    assert not usuario_pode(
        contexto["vinculo"].usuario,
        contexto["organizacao"],
        "recepcao",
        "visualizar",
    )


# --- Testes de endpoints ---


def test_cadastro_usuario_sucesso_resposta_minima_e_vinculo(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)

    resposta = cliente_api.post(URL_USUARIOS, payload_usuario(), format="json")

    assert resposta.status_code == 201
    dados = resposta.json()
    assert set(dados) == {"usuario_id", "vinculo_id", "estado"}
    usuario = Usuario.objects.get(pk=dados["usuario_id"])
    vinculo = VinculoOrganizacao.objects.get(pk=dados["vinculo_id"])
    assert usuario.email == "novo.sintetico@example.com"
    assert usuario.check_password(SENHA_SINTETICA)
    assert usuario.is_active is True
    assert vinculo.organizacao == contexto["organizacao"]
    assert vinculo.perfil == "Recepcionista"


def test_cadastro_usuario_erro_detalhado_para_email_duplicado_e_perfil_invalido(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    criar_usuario("duplicado.sintetico@example.com", "usuario-duplicado")
    payload = payload_usuario("duplicado.sintetico@example.com")
    payload["perfil"] = "Perfil Inexistente"

    resposta = cliente_api.post(URL_USUARIOS, payload, format="json")

    assert resposta.status_code == 400
    assert "email" in resposta.json()
    assert "perfil" in resposta.json()


@pytest.mark.parametrize(
    ("metodo", "url"),
    [
        ("post", URL_USUARIOS),
        ("delete", URL_USUARIOS),
        ("post", URL_VINCULOS),
        ("delete", URL_VINCULOS),
        ("post", URL_PERFIS),
        ("post", URL_PERMISSOES),
        ("delete", URL_PERMISSOES),
    ],
)
def test_endpoints_administrativos_negam_quem_nao_tem_permissao(cliente_api, metodo, url):
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "sem.admin@example.com",
        "usuario-sem-admin",
        perfil="Recepcionista",
    )
    cliente_api.force_authenticate(user=vinculo.usuario)

    resposta = getattr(cliente_api, metodo)(url, {}, format="json")

    assert resposta.status_code == 403


def test_vinculo_pode_ser_desativado_reativado_e_removido_sem_exclusao(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "vinculo.admin@example.com",
        "usuario-vinculo-admin",
        perfil="Recepcionista",
    )

    resposta_desativar = cliente_api.post(
        URL_VINCULOS,
        {"vinculo_id": vinculo.pk, "acao": "desativar"},
        format="json",
    )
    assert resposta_desativar.status_code == 200
    vinculo.refresh_from_db()
    assert vinculo.estado == VinculoOrganizacao.Estado.INATIVO
    assert not usuario_pode(vinculo.usuario, contexto["organizacao"], "recepcao", "visualizar")

    resposta_ativar = cliente_api.post(
        URL_VINCULOS,
        {"vinculo_id": vinculo.pk, "acao": "ativar"},
        format="json",
    )
    assert resposta_ativar.status_code == 200
    vinculo.refresh_from_db()
    assert vinculo.estado == VinculoOrganizacao.Estado.ATIVO
    assert usuario_pode(vinculo.usuario, contexto["organizacao"], "recepcao", "visualizar")

    resposta_remover = cliente_api.delete(URL_VINCULOS, {"vinculo_id": vinculo.pk}, format="json")
    assert resposta_remover.status_code == 200
    assert resposta_remover.json() == {"vinculo_id": vinculo.pk, "estado": "removido"}
    assert VinculoOrganizacao.objects.filter(pk=vinculo.pk).exists()
    vinculo.refresh_from_db()
    assert vinculo.estado == VinculoOrganizacao.Estado.REMOVIDO


def test_operacao_vinculo_de_outra_organizacao_retorna_400(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    outra_organizacao = Organizacao.objects.create(
        documento="12345678000195",
        nome="Outra Clínica Sintética",
    )
    vinculo_alheio = criar_vinculo(
        outra_organizacao,
        "alheio.admin@example.com",
        "usuario-alheio-admin",
        perfil="Recepcionista",
    )

    resposta = cliente_api.post(
        URL_VINCULOS,
        {"vinculo_id": vinculo_alheio.pk, "acao": "desativar"},
        format="json",
    )

    assert resposta.status_code == 400
    assert "vinculo_id" in resposta.json()
    vinculo_alheio.refresh_from_db()
    assert vinculo_alheio.estado == VinculoOrganizacao.Estado.ATIVO


def test_desativacao_usuario_bloqueia_login_e_preserva_historico(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "desativado.api@example.com",
        "usuario-desativado-api",
        perfil="Recepcionista",
    )
    registro = LogEntry.objects.create(
        user=vinculo.usuario,
        content_type_id=ContentType.objects.get_for_model(Organizacao).pk,
        object_id=contexto["organizacao"].pk,
        object_repr=contexto["organizacao"].nome,
        action_flag=ADDITION,
        change_message="Operação sintética registrada em teste.",
    )
    token = Token.objects.create(user=vinculo.usuario)

    resposta = cliente_api.delete(URL_USUARIOS, {"usuario_id": vinculo.usuario.pk}, format="json")

    assert resposta.status_code == 200
    assert resposta.json() == {"usuario_id": vinculo.usuario.pk, "ativo": False}
    vinculo.usuario.refresh_from_db()
    vinculo.refresh_from_db()
    assert vinculo.usuario.is_active is False
    assert vinculo.estado == VinculoOrganizacao.Estado.INATIVO
    assert Usuario.objects.filter(pk=vinculo.usuario.pk).exists()
    assert VinculoOrganizacao.objects.filter(pk=vinculo.pk).exists()
    assert LogEntry.objects.filter(pk=registro.pk, user=vinculo.usuario).exists()

    cliente_api.force_authenticate(user=None)
    resposta_login = cliente_api.post(
        "/api/auth/login/",
        {"email": "desativado.api@example.com", "senha": SENHA_SINTETICA},
        format="json",
    )
    assert resposta_login.status_code == 400
    assert "token" not in resposta_login.json()
    resposta_me = cliente_api.get(
        "/api/auth/me/",
        HTTP_AUTHORIZATION=f"Token {token.key}",
    )
    assert resposta_me.status_code in (401, 403)


def test_criacao_perfil_sucesso_e_erros_detalhados(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)

    resposta = cliente_api.post(
        URL_PERFIS,
        {
            "nome": "Recepção Limitada",
            "permissoes": ["recepcao.visualizar", "recepcao.visualizar"],
        },
        format="json",
    )

    assert resposta.status_code == 201
    assert resposta.json()["permissoes"] == ["recepcao.visualizar"]
    perfil = Perfil.objects.get(pk=resposta.json()["perfil_id"])
    assert perfil.organizacao == contexto["organizacao"]

    resposta_invalida = cliente_api.post(
        URL_PERFIS,
        {"nome": "Inválido", "permissoes": ["codigo.inexistente"]},
        format="json",
    )
    assert resposta_invalida.status_code == 400
    assert "permissoes" in resposta_invalida.json()

    resposta_duplicada = cliente_api.post(
        URL_PERFIS,
        {"nome": "Recepção Limitada", "permissoes": ["recepcao.visualizar"]},
        format="json",
    )
    assert resposta_duplicada.status_code == 400
    assert "nome" in resposta_duplicada.json()


def test_perfil_personalizado_rejeita_restricao_obrigatoria_sem_persistir(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)

    resposta = cliente_api.post(
        URL_PERFIS,
        {
            "nome": "Administrador Indevido",
            "permissoes": ["recepcao.visualizar", "plataforma.administrar"],
        },
        format="json",
    )

    assert resposta.status_code == 400
    corpo = resposta.json()
    assert "permissoes" in corpo
    assert "USR-020" in str(corpo["permissoes"])
    assert not Perfil.objects.filter(nome="Administrador Indevido").exists()


def test_permissao_individual_adicional_concede_e_remocao_desfaz(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "individual.adicional@example.com",
        "usuario-individual-adicional",
        perfil="Recepcionista",
    )
    assert not usuario_pode(vinculo.usuario, contexto["organizacao"], "financeiro", "receber")

    resposta = cliente_api.post(
        URL_PERMISSOES,
        {
            "vinculo_id": vinculo.pk,
            "permissao": "financeiro.receber",
            "tipo": "adicional",
        },
        format="json",
    )

    assert resposta.status_code == 201
    assert set(resposta.json()) == {"permissao_individual_id", "vinculo_id", "tipo"}
    assert usuario_pode(vinculo.usuario, contexto["organizacao"], "financeiro", "receber")
    assert not usuario_pode(vinculo.usuario, contexto["organizacao"], "financeiro", "estornar")

    resposta_remocao = cliente_api.delete(
        URL_PERMISSOES,
        {"vinculo_id": vinculo.pk, "permissao": "financeiro.receber"},
        format="json",
    )

    assert resposta_remocao.status_code == 200
    assert resposta_remocao.json() == {"removida": True}
    assert not usuario_pode(vinculo.usuario, contexto["organizacao"], "financeiro", "receber")
    assert not PermissaoIndividual.objects.filter(vinculo=vinculo).exists()


def test_permissao_individual_restritiva_limita_sem_remover_demais(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "individual.restritiva@example.com",
        "usuario-individual-restritiva",
        perfil="Recepcionista",
    )
    assert usuario_pode(vinculo.usuario, contexto["organizacao"], "recepcao", "cancelar")

    resposta = cliente_api.post(
        URL_PERMISSOES,
        {
            "vinculo_id": vinculo.pk,
            "permissao": "recepcao.cancelar",
            "tipo": "restritiva",
        },
        format="json",
    )

    assert resposta.status_code == 201
    assert not usuario_pode(vinculo.usuario, contexto["organizacao"], "recepcao", "cancelar")
    assert usuario_pode(vinculo.usuario, contexto["organizacao"], "recepcao", "visualizar")


def test_adicional_individual_rejeita_restricao_obrigatoria_com_400(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "individual.proibida@example.com",
        "usuario-individual-proibida",
        perfil="Recepcionista",
    )

    resposta = cliente_api.post(
        URL_PERMISSOES,
        {
            "vinculo_id": vinculo.pk,
            "permissao": "plataforma.administrar",
            "tipo": "adicional",
        },
        format="json",
    )

    assert resposta.status_code == 400
    assert "permissao" in resposta.json()
    assert not PermissaoIndividual.objects.filter(vinculo=vinculo).exists()


def test_payloads_invalidos_retornam_400_detalhado(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)

    respostas = [
        cliente_api.post(URL_USUARIOS, {}, format="json"),
        cliente_api.post(URL_VINCULOS, {"acao": "desativar"}, format="json"),
        cliente_api.post(URL_PERFIS, {"nome": "Sem permissões", "permissoes": []}, format="json"),
        cliente_api.post(URL_PERMISSOES, {}, format="json"),
    ]

    assert all(resposta.status_code == 400 for resposta in respostas)
    assert all(resposta.json() for resposta in respostas)


def test_desativacao_usuario_exige_vinculo_nao_removido(cliente_api):
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "removido.desativacao@example.com",
        "usuario-removido-desativacao",
        perfil="Recepcionista",
    )
    vinculo.estado = VinculoOrganizacao.Estado.REMOVIDO
    vinculo.save(update_fields=["estado", "atualizado_em"])

    resposta = cliente_api.delete(URL_USUARIOS, {"usuario_id": vinculo.usuario.pk}, format="json")

    assert resposta.status_code == 400
    assert "usuario_id" in resposta.json()
    vinculo.refresh_from_db()
    vinculo.usuario.refresh_from_db()
    assert vinculo.estado == VinculoOrganizacao.Estado.REMOVIDO
    assert vinculo.usuario.is_active is True
