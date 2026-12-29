"""Testes de borda de segurança do contexto de trabalho (adicionados pelo QA).

Cobrem tentativas de burlar o isolamento de tenant via contexto:
contexto como prova de permissão, organização inativa, usuário desativado
e injeção manual de cabeçalhos intermediários.
"""

import pytest
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.comum.tenant import limpar_organizacao
from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

CNPJ_QA_1 = "11222333000181"
CNPJ_QA_2 = "12345678000195"
URL_CONTEXTO = "/api/auth/contexto/"
URL_ME = "/api/auth/me/"
URL_ADMIN_USUARIOS = "/api/usuarios/admin/usuarios/"
SENHA_SINTETICA = "senha-sintetica-123"


@pytest.fixture()
def cliente_api():
    return APIClient()


@pytest.fixture(autouse=True)
def limpar_contexto_tenant_apos_teste():
    yield
    limpar_organizacao()


def criar_usuario(email: str, username: str) -> Usuario:
    return Usuario.objects.create_user(username=username, email=email, password=SENHA_SINTETICA)


def autenticar_por_token(cliente: APIClient, usuario: Usuario) -> Token:
    token = Token.objects.create(user=usuario)
    cliente.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return token


def payload_novo_usuario(email: str) -> dict:
    return {
        "email": email,
        "nome": "Operador Sintético QA",
        "senha": SENHA_SINTETICA,
        "perfil": "Recepcionista",
        "configuracoes": {},
    }


def test_contexto_nao_e_prova_de_permissao_na_organizacao_selecionada(cliente_api):
    """Administrador na org1 mas Recepcionista na org2: selecionar org2 não pode
    autorizar operação administrativa — contexto define escopo, não permissão."""
    carregar_dados_iniciais()
    org1 = Organizacao.objects.create(documento=CNPJ_QA_1, nome="Clínica QA Um")
    org2 = Organizacao.objects.create(documento=CNPJ_QA_2, nome="Clínica QA Dois")
    usuario = criar_usuario("qa.escopo@example.com", "usuario-qa-escopo")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=org1, perfil="Administrador")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=org2, perfil="Recepcionista")
    autenticar_por_token(cliente_api, usuario)

    selecao = cliente_api.post(URL_CONTEXTO, {"organizacao_id": org2.pk}, format="json")
    assert selecao.status_code == status.HTTP_200_OK

    resposta = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.qa1@example.com"),
        format="json",
    )

    assert resposta.status_code == status.HTTP_403_FORBIDDEN
    assert not VinculoOrganizacao.objects.filter(usuario__email="operador.qa1@example.com").exists()


def test_selecao_de_organizacao_inativa_com_vinculo_ativo(cliente_api):
    """Organização inativa (contrato suspenso) com vínculo ainda ativo:
    verifica se a seleção é aceita e se a operação seguinte é possível."""
    carregar_dados_iniciais()
    org_inativa = Organizacao.objects.create(
        documento=CNPJ_QA_1,
        nome="Clínica Suspensa QA",
        estado=Organizacao.Estado.INATIVA,
    )
    usuario = criar_usuario("qa.inativa@example.com", "usuario-qa-inativa")
    VinculoOrganizacao.objects.create(
        usuario=usuario, organizacao=org_inativa, perfil="Administrador"
    )
    autenticar_por_token(cliente_api, usuario)

    resposta_get = cliente_api.get(URL_CONTEXTO)
    listada = any(org["id"] == org_inativa.pk for org in resposta_get.json()["organizacoes"])
    selecao = cliente_api.post(URL_CONTEXTO, {"organizacao_id": org_inativa.pk}, format="json")

    # Registro de comportamento para o relatório: não deve ser possível operar
    # em organização inativa mesmo com vínculo ativo.
    resultado = {
        "listada_no_get": listada,
        "selecao_status": selecao.status_code,
    }
    if selecao.status_code == status.HTTP_200_OK:
        operacao = cliente_api.post(
            URL_ADMIN_USUARIOS,
            payload_novo_usuario("operador.qa2@example.com"),
            format="json",
        )
        resultado["operacao_status"] = operacao.status_code

    # A organização inativa não deveria ser listada, selecionável nem operável.
    assert not listada, f"Organização inativa listada no GET: {resultado}"
    assert selecao.status_code in (
        status.HTTP_400_BAD_REQUEST,
        status.HTTP_403_FORBIDDEN,
    ), f"Organização inativa selecionável/operável: {resultado}"


def test_usuario_desativado_nao_opera_mesmo_com_contexto_valido(cliente_api):
    """Usuário desativado (is_active=False) com contexto persistido na sessão
    não pode operar, mesmo que o token ainda exista no banco."""
    carregar_dados_iniciais()
    org = Organizacao.objects.create(documento=CNPJ_QA_1, nome="Clínica QA")
    usuario = criar_usuario("qa.desativado@example.com", "usuario-qa-desativado")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=org, perfil="Administrador")
    autenticar_por_token(cliente_api, usuario)
    selecao = cliente_api.post(URL_CONTEXTO, {"organizacao_id": org.pk}, format="json")
    assert selecao.status_code == status.HTTP_200_OK

    usuario.is_active = False
    usuario.save(update_fields=["is_active"])

    resposta_me = cliente_api.get(URL_ME)
    resposta_admin = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.qa3@example.com"),
        format="json",
    )

    assert resposta_me.status_code in (
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    )
    assert resposta_admin.status_code in (
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    )
    assert not VinculoOrganizacao.objects.filter(usuario__email="operador.qa3@example.com").exists()


def test_injecao_manual_de_x_unidade_id_nao_autorizada_e_negada(cliente_api):
    """Sem unidade no contexto, o cliente injeta X-Unidade-Id de unidade sem
    vínculo: o motor de autorização deve continuar negando a operação."""
    carregar_dados_iniciais()
    org = Organizacao.objects.create(documento=CNPJ_QA_1, nome="Clínica QA")
    unidade_nao_autorizada = Unidade.objects.create(organizacao=org, nome="Unidade Restrita QA")
    usuario = criar_usuario("qa.injecao@example.com", "usuario-qa-injecao")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=org, perfil="Administrador")
    autenticar_por_token(cliente_api, usuario)
    selecao = cliente_api.post(URL_CONTEXTO, {"organizacao_id": org.pk}, format="json")
    assert selecao.status_code == status.HTTP_200_OK

    resposta = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.qa4@example.com"),
        format="json",
        HTTP_X_UNIDADE_ID=str(unidade_nao_autorizada.pk),
    )

    assert resposta.status_code == status.HTTP_403_FORBIDDEN
    assert not VinculoOrganizacao.objects.filter(usuario__email="operador.qa4@example.com").exists()


def test_unidade_autorizada_no_contexto_alimenta_operacao(cliente_api):
    """Com unidade autorizada selecionada, a operação na unidade é permitida —
    prova positiva de que o contexto alimenta o tenant sem quebrar o fluxo."""
    carregar_dados_iniciais()
    org = Organizacao.objects.create(documento=CNPJ_QA_1, nome="Clínica QA")
    unidade = Unidade.objects.create(organizacao=org, nome="Unidade Central QA")
    usuario = criar_usuario("qa.positivo@example.com", "usuario-qa-positivo")
    vinculo = VinculoOrganizacao.objects.create(
        usuario=usuario, organizacao=org, perfil="Administrador"
    )
    VinculoUnidade.objects.create(vinculo_organizacional=vinculo, unidade=unidade)
    autenticar_por_token(cliente_api, usuario)
    selecao = cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": org.pk, "unidade_id": unidade.pk},
        format="json",
    )
    assert selecao.status_code == status.HTTP_200_OK

    resposta = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.qa5@example.com"),
        format="json",
    )

    assert resposta.status_code == status.HTTP_201_CREATED


def test_contexto_nao_pode_ser_selecionado_com_vinculo_inativo(cliente_api):
    """Vínculo organizacional inativo não pode ser selecionado como contexto."""
    org = Organizacao.objects.create(documento=CNPJ_QA_1, nome="Clínica QA")
    usuario = criar_usuario("qa.vinculo.inativo@example.com", "usuario-qa-vinc-inativo")
    VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=org,
        estado=VinculoOrganizacao.Estado.INATIVO,
    )
    autenticar_por_token(cliente_api, usuario)

    selecao = cliente_api.post(URL_CONTEXTO, {"organizacao_id": org.pk}, format="json")
    resposta_get = cliente_api.get(URL_CONTEXTO)

    assert selecao.status_code == status.HTTP_403_FORBIDDEN
    assert resposta_get.json()["organizacoes"] == []


def test_sessao_antiga_com_contexto_pre_suspensao_nao_opera(cliente_api):
    """Contexto selecionado enquanto a organização estava ativa: após a
    suspensão da organização, a sessão antiga não pode mais operar — nem
    expõe contexto em /me/ e no GET, nem executa operação administrativa,
    mesmo injetando X-Organizacao-Id manualmente."""
    carregar_dados_iniciais()
    org = Organizacao.objects.create(documento=CNPJ_QA_1, nome="Clínica Pré-Suspensão QA")
    usuario = criar_usuario("qa.pre-suspensao@example.com", "usuario-qa-pre-suspensao")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=org, perfil="Administrador")
    autenticar_por_token(cliente_api, usuario)
    selecao = cliente_api.post(URL_CONTEXTO, {"organizacao_id": org.pk}, format="json")
    assert selecao.status_code == status.HTTP_200_OK

    org.estado = Organizacao.Estado.INATIVA
    org.save(update_fields=["estado"])

    resposta_get = cliente_api.get(URL_CONTEXTO)
    corpo_get = resposta_get.json()
    assert all(item["id"] != org.pk for item in corpo_get["organizacoes"])
    assert corpo_get["contexto_ativo"] is None

    resposta_me = cliente_api.get(URL_ME)
    assert "contexto_ativo" not in resposta_me.json()

    resposta_admin = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.qa6@example.com"),
        format="json",
    )
    resposta_admin_injetada = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.qa7@example.com"),
        format="json",
        HTTP_X_ORGANIZACAO_ID=str(org.pk),
    )

    assert resposta_admin.status_code == status.HTTP_403_FORBIDDEN
    assert resposta_admin_injetada.status_code == status.HTTP_403_FORBIDDEN
    assert not VinculoOrganizacao.objects.filter(usuario__email="operador.qa6@example.com").exists()
    assert not VinculoOrganizacao.objects.filter(usuario__email="operador.qa7@example.com").exists()
