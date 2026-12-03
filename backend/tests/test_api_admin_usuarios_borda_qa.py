"""Testes de borda adicionados pelo QA — ataques e LGPD (T-03-04)."""

import pytest
from rest_framework.test import APIClient

from apps.organizacoes.modelos import Organizacao
from apps.usuarios.autorizacao import usuario_pode
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao
from apps.usuarios.seeds_perfis import carregar_dados_iniciais
from tests.test_api_admin_usuarios import (
    URL_PERFIS,
    URL_PERMISSOES,
    URL_USUARIOS,
    URL_VINCULOS,
    autenticar_administrador,
    criar_administrador,
    criar_vinculo,
    payload_usuario,
)

pytestmark = pytest.mark.django_db


@pytest.fixture()
def cliente_api():
    return APIClient()


def criar_segunda_organizacao() -> Organizacao:
    return Organizacao.objects.create(documento="12345678000195", nome="Org B Sintética")


def test_ataque_escopo_cruzado_cadastro_com_cabecalho_de_outra_organizacao(cliente_api):
    """Admin da org A com X-Organizacao-Id da org B não pode criar usuário em B."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    org_b = criar_segunda_organizacao()

    resposta = cliente_api.post(
        URL_USUARIOS,
        payload_usuario("invasor.crossorg@example.com"),
        format="json",
        HTTP_X_ORGANIZACAO_ID=str(org_b.pk),
    )

    assert resposta.status_code == 403
    assert not Usuario.objects.filter(email="invasor.crossorg@example.com").exists()
    assert not VinculoOrganizacao.objects.filter(organizacao=org_b).exists()


def test_ataque_escopo_cruzado_operacao_em_vinculo_de_outra_organizacao(cliente_api):
    """Admin da org A não desativa vínculo da org B nem com o id exato (IDOR)."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    org_b = criar_segunda_organizacao()
    vinculo_b = criar_vinculo(
        org_b, "vitima.crossorg@example.com", "usuario-vitima-cross", "Recepcionista"
    )

    resposta = cliente_api.post(
        URL_VINCULOS, {"vinculo_id": vinculo_b.pk, "acao": "desativar"}, format="json"
    )

    assert resposta.status_code == 400
    vinculo_b.refresh_from_db()
    assert vinculo_b.estado == VinculoOrganizacao.Estado.ATIVO

    resposta_delete = cliente_api.delete(
        URL_USUARIOS, {"usuario_id": vinculo_b.usuario.pk}, format="json"
    )
    assert resposta_delete.status_code == 400
    vinculo_b.usuario.refresh_from_db()
    assert vinculo_b.usuario.is_active is True


def test_ataque_idor_permissao_individual_em_vinculo_de_outra_organizacao(cliente_api):
    """Concessão individual em vínculo de outra organização é rejeitada."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    org_b = criar_segunda_organizacao()
    vinculo_b = criar_vinculo(org_b, "idor.perm@example.com", "usuario-idor-perm", "Recepcionista")

    resposta = cliente_api.post(
        URL_PERMISSOES,
        {"vinculo_id": vinculo_b.pk, "permissao": "financeiro.receber", "tipo": "adicional"},
        format="json",
    )

    assert resposta.status_code == 400
    assert not usuario_pode(vinculo_b.usuario, org_b, "financeiro", "receber")


def test_ataque_criacao_de_administrador_saas_pela_api_e_bloqueada(cliente_api):
    """USR-020: perfil com plataforma.administrar não pode ser atribuído pela API.

    O perfil predefinido "Administrador SaaS" contém a restrição obrigatória
    plataforma.administrar; um admin de organização não pode criar conta com
    esse perfil, pois equivaleria a criar administrador da plataforma.
    """
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    payload = payload_usuario("saas.indevido@example.com")
    payload["perfil"] = "Administrador SaaS"

    resposta = cliente_api.post(URL_USUARIOS, payload, format="json")

    assert resposta.status_code == 400, (
        f"API permitiu criar usuário com perfil Administrador SaaS: {resposta.status_code} "
        f"{resposta.json()}"
    )
    assert not Usuario.objects.filter(email="saas.indevido@example.com").exists()


def test_ataque_campos_de_superusuario_no_payload_sao_ignorados_ou_rejeitados(cliente_api):
    """Payload com is_superuser/is_staff não pode elevar privilégios da conta."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    payload = payload_usuario("superuser.indevido@example.com")
    payload["is_superuser"] = True
    payload["is_staff"] = True

    resposta = cliente_api.post(URL_USUARIOS, payload, format="json")

    usuario = Usuario.objects.filter(email="superuser.indevido@example.com").first()
    if resposta.status_code == 201:
        assert usuario is not None
        assert usuario.is_superuser is False
        assert usuario.is_staff is False


def test_lgpd_resposta_de_cadastro_nao_expoe_hash_de_senha_nem_dados_pessoais(cliente_api):
    """Resposta 201 traz apenas ids/estado; nem hash da senha nem e-mail/nome."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)

    resposta = cliente_api.post(URL_USUARIOS, payload_usuario(), format="json")

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert set(corpo) == {"usuario_id", "vinculo_id", "estado"}
    texto = resposta.content.decode()
    assert "senha" not in texto.lower()
    assert "pbkdf2" not in texto.lower()
    assert "novo.sintetico@example.com" not in texto
    usuario = Usuario.objects.get(pk=corpo["usuario_id"])
    assert usuario.password.startswith("pbkdf2")  # senha nunca em claro no banco


def test_lgpd_erros_de_validacao_nao_vazam_dados_de_outras_organizacoes(cliente_api):
    """Erro 400 por vínculo alheio não revela dados do usuário/org de destino."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    org_b = criar_segunda_organizacao()
    vinculo_b = criar_vinculo(
        org_b, "vitima.lgpd@example.com", "usuario-vitima-lgpd", "Recepcionista"
    )

    resposta = cliente_api.post(
        URL_VINCULOS, {"vinculo_id": vinculo_b.pk, "acao": "desativar"}, format="json"
    )

    assert resposta.status_code == 400
    texto = resposta.content.decode()
    assert "vitima.lgpd@example.com" not in texto
    assert "Org B Sintética" not in texto
    assert str(org_b.pk) not in texto


def test_ataque_sombra_perfil_personalizado_homonimo_nao_escala_para_plataforma(cliente_api):
    """Sombreamento: personalizado "Administrador SaaS" sem restrições na org.

    A validação e a resolução efetiva usam a mesma precedência (personalizado
    da org primeiro); mesmo que o cadastro passe, o usuário jamais pode
    receber plataforma.administrar — comparação com permissões efetivas.
    """
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)
    resposta_perfil = cliente_api.post(
        URL_PERFIS,
        {"nome": "Administrador SaaS", "permissoes": ["recepcao.visualizar"]},
        format="json",
    )
    assert resposta_perfil.status_code == 201

    payload = payload_usuario("sombra.saas@example.com")
    payload["perfil"] = "Administrador SaaS"
    resposta = cliente_api.post(URL_USUARIOS, payload, format="json")

    if resposta.status_code == 201:
        usuario = Usuario.objects.get(email="sombra.saas@example.com")
        vinculo = VinculoOrganizacao.objects.get(usuario=usuario)
        assert not usuario_pode(usuario, contexto["organizacao"], "plataforma", "administrar")
        assert vinculo.perfil == "Administrador SaaS"


def test_ataque_cadastro_com_outros_perfis_predefinidos_nao_concede_plataforma(cliente_api):
    """Varredura: nenhum perfil atribuível pela API pode conceder plataforma.administrar."""
    contexto = criar_administrador()
    autenticar_administrador(cliente_api, contexto)

    for indice, nome_perfil in enumerate(
        ["Administrador", "Recepcionista", "Médico", "Financeiro", "Proprietário"]
    ):
        payload = payload_usuario(f"varredura{indice}@example.com")
        payload["perfil"] = nome_perfil
        resposta = cliente_api.post(URL_USUARIOS, payload, format="json")
        if resposta.status_code == 201:
            usuario = Usuario.objects.get(email=f"varredura{indice}@example.com")
            assert not usuario_pode(usuario, contexto["organizacao"], "plataforma", "administrar")


def test_nao_autenticado_recebe_403_ou_401_sem_vazar(cliente_api):
    """Sem credencial alguma, endpoints administrativos negam acesso."""
    carregar_dados_iniciais()
    resposta = cliente_api.post(URL_USUARIOS, payload_usuario(), format="json")

    assert resposta.status_code in (401, 403)
    assert not Usuario.objects.filter(email="novo.sintetico@example.com").exists()
