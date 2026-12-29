"""Testes e step definitions do contexto de trabalho organização/unidade."""

import pytest
from pytest_bdd import given, scenario, then, when
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.comum.tenant import limpar_organizacao
from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

CNPJ_SINTETICO_1 = "11222333000181"
CNPJ_SINTETICO_2 = "12345678000195"
CNPJ_SINTETICO_3 = "11444777000161"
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


def criar_organizacao(documento: str, nome: str) -> Organizacao:
    return Organizacao.objects.create(documento=documento, nome=nome)


def criar_usuario(email: str, username: str) -> Usuario:
    return Usuario.objects.create_user(
        username=username,
        email=email,
        password=SENHA_SINTETICA,
    )


def autenticar_por_token(cliente: APIClient, usuario: Usuario) -> None:
    token = Token.objects.create(user=usuario)
    cliente.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")


def criar_usuario_com_duas_organizacoes() -> dict:
    carregar_dados_iniciais()
    organizacao_1 = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética Um")
    organizacao_2 = criar_organizacao(CNPJ_SINTETICO_2, "Clínica Sintética Dois")
    usuario = criar_usuario("contexto.sintetico@example.com", "usuario-contexto")
    vinculo_1 = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao_1,
        perfil="Administrador",
    )
    vinculo_2 = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao_2,
        perfil="Administrador",
    )
    return {
        "usuario": usuario,
        "organizacao_1": organizacao_1,
        "organizacao_2": organizacao_2,
        "vinculo_1": vinculo_1,
        "vinculo_2": vinculo_2,
    }


def payload_novo_usuario(email: str = "operador.contexto@example.com") -> dict:
    return {
        "email": email,
        "nome": "Operador Sintético",
        "senha": SENHA_SINTETICA,
        "perfil": "Recepcionista",
        "configuracoes": {},
    }


# --- BDD: alternância de contexto entre organizações ---


@scenario("features/usuarios_e_vinculos.feature", "Alternância de contexto entre organizações")
def test_bdd_alternancia_contexto_organizacoes():
    pass


@given("que um usuário possui vínculos ativos em duas organizações", target_fixture="contexto")
def usuario_com_vinculos_ativos_em_duas_organizacoes(cliente_api):
    contexto = criar_usuario_com_duas_organizacoes()
    contexto["cliente"] = cliente_api
    autenticar_por_token(cliente_api, contexto["usuario"])
    return contexto


@when("ele seleciona uma organização como contexto ativo")
def selecionar_organizacao_como_contexto_ativo(contexto):
    contexto["resposta_selecao"] = contexto["cliente"].post(
        URL_CONTEXTO,
        {"organizacao_id": contexto["organizacao_2"].pk},
        format="json",
    )


@then("o contexto vigente passa a ser a organização selecionada")
def contexto_vigente_e_organizacao_selecionada(contexto):
    assert contexto["resposta_selecao"].status_code == status.HTTP_200_OK
    resposta_me = contexto["cliente"].get(URL_ME)
    assert resposta_me.status_code == status.HTTP_200_OK
    contexto_ativo = resposta_me.json()["contexto_ativo"]
    assert contexto_ativo["organizacao"]["id"] == contexto["organizacao_2"].pk
    assert contexto_ativo["unidade"] is None


@then("as operações seguintes respeitam esse contexto")
def operacoes_seguintes_respeitam_contexto(contexto):
    resposta = contexto["cliente"].post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.bdd@example.com"),
        format="json",
    )
    assert resposta.status_code == status.HTTP_201_CREATED
    vinculo_criado = VinculoOrganizacao.objects.get(pk=resposta.json()["vinculo_id"])
    assert vinculo_criado.organizacao == contexto["organizacao_2"]
    assert vinculo_criado.organizacao != contexto["organizacao_1"]


# --- BDD: alternância de unidade exige autorização ---


@scenario("features/usuarios_e_vinculos.feature", "Alternância entre unidades exige autorização")
def test_bdd_alternancia_unidade_exige_autorizacao():
    pass


@given(
    "que um usuário tem vínculo em uma organização com duas unidades",
    target_fixture="contexto",
)
def usuario_com_vinculo_em_organizacao_com_duas_unidades(cliente_api):
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("unidades.contexto@example.com", "usuario-contexto-unidades")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    unidade_autorizada = Unidade.objects.create(
        organizacao=organizacao,
        nome="Unidade Autorizada",
    )
    unidade_negada = Unidade.objects.create(
        organizacao=organizacao,
        nome="Unidade Não Autorizada",
    )
    autenticar_por_token(cliente_api, usuario)
    return {
        "cliente": cliente_api,
        "usuario": usuario,
        "organizacao": organizacao,
        "vinculo": vinculo,
        "unidade_autorizada": unidade_autorizada,
        "unidade_negada": unidade_negada,
    }


@given("possui autorização apenas para uma unidade")
def possui_autorizacao_apenas_para_uma_unidade(contexto):
    VinculoUnidade.objects.create(
        vinculo_organizacional=contexto["vinculo"],
        unidade=contexto["unidade_autorizada"],
    )


@when("ele tenta selecionar a unidade não autorizada")
def tentar_selecionar_unidade_nao_autorizada(contexto):
    contexto["resposta_selecao"] = contexto["cliente"].post(
        URL_CONTEXTO,
        {
            "organizacao_id": contexto["organizacao"].pk,
            "unidade_id": contexto["unidade_negada"].pk,
        },
        format="json",
    )


@then("a alternância é negada")
def alternancia_de_unidade_e_negada(contexto):
    assert contexto["resposta_selecao"].status_code == status.HTTP_403_FORBIDDEN
    resposta_me = contexto["cliente"].get(URL_ME)
    assert "contexto_ativo" not in resposta_me.json()


# --- Testes de API dos critérios de aceite ---


def test_get_contexto_lista_vinculos_ativos_e_unidades_autorizadas_minimas(cliente_api):
    organizacao_ativa = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Disponível")
    organizacao_inativa = criar_organizacao(CNPJ_SINTETICO_2, "Clínica Indisponível")
    usuario = criar_usuario("listagem.contexto@example.com", "usuario-listagem-contexto")
    vinculo_ativo = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao_ativa,
    )
    VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao_inativa,
        estado=VinculoOrganizacao.Estado.INATIVO,
    )
    unidade_autorizada = Unidade.objects.create(
        organizacao=organizacao_ativa,
        nome="Unidade Autorizada",
    )
    unidade_inativa = Unidade.objects.create(
        organizacao=organizacao_ativa,
        nome="Unidade Inativa",
    )
    Unidade.objects.create(organizacao=organizacao_ativa, nome="Unidade Sem Vínculo")
    VinculoUnidade.objects.create(
        vinculo_organizacional=vinculo_ativo,
        unidade=unidade_autorizada,
    )
    VinculoUnidade.objects.create(
        vinculo_organizacional=vinculo_ativo,
        unidade=unidade_inativa,
        estado=VinculoUnidade.Estado.INATIVO,
    )
    autenticar_por_token(cliente_api, usuario)

    resposta = cliente_api.get(URL_CONTEXTO)

    assert resposta.status_code == status.HTTP_200_OK
    dados = resposta.json()
    assert dados["contexto_ativo"] is None
    assert dados["organizacoes"] == [
        {
            "id": organizacao_ativa.pk,
            "nome": "Clínica Disponível",
            "unidades": [{"id": unidade_autorizada.pk, "nome": "Unidade Autorizada"}],
        }
    ]
    assert "documento" not in dados["organizacoes"][0]
    assert "documento" not in resposta.content.decode()


def test_post_contexto_com_unidade_persiste_e_me_inclui_contexto_ativo(cliente_api):
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("selecao.contexto@example.com", "usuario-selecao-contexto")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade Central")
    VinculoUnidade.objects.create(vinculo_organizacional=vinculo, unidade=unidade)
    autenticar_por_token(cliente_api, usuario)

    resposta = cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": organizacao.pk, "unidade_id": unidade.pk},
        format="json",
    )

    assert resposta.status_code == status.HTTP_200_OK
    assert resposta.json()["contexto_ativo"] == {
        "organizacao": {"id": organizacao.pk, "nome": organizacao.nome},
        "unidade": {"id": unidade.pk, "nome": unidade.nome},
    }

    resposta_contexto = cliente_api.get(URL_CONTEXTO)
    assert resposta_contexto.json()["contexto_ativo"]["unidade"]["id"] == unidade.pk

    resposta_me = cliente_api.get(URL_ME)
    assert resposta_me.status_code == status.HTTP_200_OK
    assert resposta_me.json()["id"] == usuario.pk
    assert resposta_me.json()["email"] == usuario.email
    assert resposta_me.json()["contexto_ativo"]["organizacao"]["id"] == organizacao.pk
    assert resposta_me.json()["contexto_ativo"]["unidade"]["id"] == unidade.pk


def test_post_contexto_sem_unidade_limpa_unidade_ativa_anterior(cliente_api):
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("troca.contexto@example.com", "usuario-troca-contexto")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade Central")
    VinculoUnidade.objects.create(vinculo_organizacional=vinculo, unidade=unidade)
    autenticar_por_token(cliente_api, usuario)
    cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": organizacao.pk, "unidade_id": unidade.pk},
        format="json",
    )

    resposta = cliente_api.post(URL_CONTEXTO, {"organizacao_id": organizacao.pk}, format="json")

    assert resposta.status_code == status.HTTP_200_OK
    assert resposta.json()["contexto_ativo"]["unidade"] is None
    assert cliente_api.get(URL_ME).json()["contexto_ativo"]["unidade"] is None


def test_selecionar_organizacao_inexistente_ou_sem_vinculo_e_recusada(cliente_api):
    organizacao_com_vinculo = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Com Vínculo")
    organizacao_sem_vinculo = criar_organizacao(CNPJ_SINTETICO_2, "Clínica Sem Vínculo")
    usuario = criar_usuario("negacao.contexto@example.com", "usuario-negacao-contexto")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao_com_vinculo)
    autenticar_por_token(cliente_api, usuario)

    inexistente = cliente_api.post(URL_CONTEXTO, {"organizacao_id": 999999}, format="json")
    sem_vinculo = cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": organizacao_sem_vinculo.pk},
        format="json",
    )

    assert inexistente.status_code == status.HTTP_400_BAD_REQUEST
    assert sem_vinculo.status_code == status.HTTP_403_FORBIDDEN
    assert "contexto_ativo" not in cliente_api.get(URL_ME).json()


def test_unidade_de_outra_organizacao_retorna_400(cliente_api):
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética Um")
    outra_organizacao = criar_organizacao(CNPJ_SINTETICO_2, "Clínica Sintética Dois")
    unidade_alheia = Unidade.objects.create(
        organizacao=outra_organizacao,
        nome="Unidade Alheia",
    )
    usuario = criar_usuario("unidade.invalida@example.com", "usuario-unidade-invalida")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    autenticar_por_token(cliente_api, usuario)

    resposta = cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": organizacao.pk, "unidade_id": unidade_alheia.pk},
        format="json",
    )

    assert resposta.status_code == status.HTTP_400_BAD_REQUEST
    assert "unidade_id" in resposta.json()


def test_contexto_selecionado_alimenta_isolamento_de_tenant_nas_operacoes(cliente_api):
    contexto = criar_usuario_com_duas_organizacoes()
    autenticar_por_token(cliente_api, contexto["usuario"])
    selecao = cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": contexto["organizacao_2"].pk},
        format="json",
    )
    assert selecao.status_code == status.HTTP_200_OK

    resposta = cliente_api.post(URL_ADMIN_USUARIOS, payload_novo_usuario(), format="json")

    assert resposta.status_code == status.HTTP_201_CREATED
    vinculo_criado = VinculoOrganizacao.objects.get(pk=resposta.json()["vinculo_id"])
    assert vinculo_criado.organizacao == contexto["organizacao_2"]
    assert vinculo_criado.organizacao != contexto["organizacao_1"]


def test_contexto_deixa_de_ser_exibido_quando_vinculo_e_desativado(cliente_api):
    contexto = criar_usuario_com_duas_organizacoes()
    autenticar_por_token(cliente_api, contexto["usuario"])
    cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": contexto["organizacao_2"].pk},
        format="json",
    )
    contexto["vinculo_2"].estado = VinculoOrganizacao.Estado.INATIVO
    contexto["vinculo_2"].save(update_fields=["estado", "atualizado_em"])

    resposta_me = cliente_api.get(URL_ME)
    resposta_contexto = cliente_api.get(URL_CONTEXTO)

    assert "contexto_ativo" not in resposta_me.json()
    assert resposta_contexto.json()["contexto_ativo"] is None


def test_contexto_exige_autenticacao(cliente_api):
    resposta_get = cliente_api.get(URL_CONTEXTO)
    resposta_post = cliente_api.post(URL_CONTEXTO, {"organizacao_id": 1}, format="json")

    assert resposta_get.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)
    assert resposta_post.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)


def test_contexto_de_um_usuario_nao_alimenta_operacao_de_outro_na_mesma_sessao(cliente_api):
    contexto = criar_usuario_com_duas_organizacoes()
    outro_usuario = criar_usuario("outro.contexto@example.com", "usuario-outro-contexto")
    VinculoOrganizacao.objects.create(
        usuario=outro_usuario,
        organizacao=contexto["organizacao_1"],
        perfil="Administrador",
    )
    autenticar_por_token(cliente_api, contexto["usuario"])
    cliente_api.post(
        URL_CONTEXTO,
        {"organizacao_id": contexto["organizacao_2"].pk},
        format="json",
    )
    autenticar_por_token(cliente_api, outro_usuario)

    resposta = cliente_api.post(
        URL_ADMIN_USUARIOS,
        payload_novo_usuario("operador.outro@example.com"),
        format="json",
    )

    assert resposta.status_code == status.HTTP_201_CREATED
    vinculo_criado = VinculoOrganizacao.objects.get(pk=resposta.json()["vinculo_id"])
    assert vinculo_criado.organizacao == contexto["organizacao_1"]
    assert vinculo_criado.organizacao != contexto["organizacao_2"]
