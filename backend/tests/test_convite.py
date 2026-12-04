"""Step definitions dos cenários de convite e primeiro acesso, e testes do aceite."""

import threading
import uuid

import pytest
from django.core.management import call_command
from django.db import connections
from django.test import Client
from pytest_bdd import given, scenario, then, when

from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao
from apps.organizacoes.servicos import cadastrar_organizacao
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao

pytestmark = pytest.mark.django_db

CNPJ_VALIDO = "11222333000181"
EMAIL_CONVIDADO = "convidado.sintetico@example.com"
SENHA_VALIDA = "senha-sintetica-forte-abc1"


def url_convite(token):
    return f"/api/auth/convite/{token}/"


def url_aceite(token):
    return f"/api/auth/convite/{token}/aceitar/"


def _criar_convite():
    organizacao = cadastrar_organizacao(
        documento=CNPJ_VALIDO,
        nome="Clínica Sintética",
        nome_unidade="Unidade Matriz",
        nome_responsavel="Responsável Sintético",
        email_responsavel=EMAIL_CONVIDADO,
    )
    return ContatoOrganizacao.objects.get(organizacao=organizacao)


def _aceitar(client, token, senha=SENHA_VALIDA):
    return client.post(
        url_aceite(token),
        {"nome": "Responsável Sintético", "senha": senha, "confirmacao_senha": senha},
    )


# --- Cenário 1: Aceite de convite com token válido ---


@scenario("features/convite_e_primeiro_acesso.feature", "Aceite de convite com token válido")
def test_aceite_convite_token_valido():
    pass


@scenario(
    "features/convite_e_primeiro_acesso.feature", "Token inválido ou já utilizado é rejeitado"
)
def test_token_invalido_ou_utilizado_rejeitado():
    pass


@scenario("features/convite_e_primeiro_acesso.feature", "Primeiro acesso após aceite")
def test_primeiro_acesso_apos_aceite():
    pass


@given("que existe um convite pendente com token válido", target_fixture="convite")
def convite_pendente():
    return _criar_convite()


@when(
    "o convidado envia nome e senha para o endpoint de aceite",
    target_fixture="resposta",
)
def enviar_aceite_valido(client, convite):
    return _aceitar(client, convite.token_convite)


@then("a conta de usuário é criada ativa")
def conta_criada_ativa(resposta):
    assert resposta.status_code == 201
    usuario = Usuario.objects.get(email=EMAIL_CONVIDADO)
    assert usuario.is_active


@then("o vínculo com a organização é estabelecido")
def vinculo_estabelecido(convite):
    vinculo = VinculoOrganizacao.objects.get(
        usuario__email=EMAIL_CONVIDADO, organizacao=convite.organizacao
    )
    assert vinculo.estado == VinculoOrganizacao.Estado.ATIVO
    assert vinculo.perfil == "Proprietário"


@then("o convite não pode ser reutilizado")
def convite_nao_reutilizavel(client, convite):
    convite.refresh_from_db()
    assert convite.estado == ContatoOrganizacao.Estado.VALIDADO
    resposta = _aceitar(client, convite.token_convite)
    assert resposta.status_code == 410
    assert Usuario.objects.filter(email=EMAIL_CONVIDADO).count() == 1


# --- Cenário 2: Token inválido ou já utilizado é rejeitado ---


@given("que um convite já foi utilizado", target_fixture="convite")
def convite_ja_utilizado(client):
    contato = _criar_convite()
    resposta = _aceitar(client, contato.token_convite)
    assert resposta.status_code == 201
    return contato


@when("alguém tenta aceitar com o mesmo token", target_fixture="resposta")
def aceitar_mesmo_token(client, convite):
    return _aceitar(client, convite.token_convite)


@then("o aceite é rejeitado com erro claro")
def aceite_rejeitado_erro_claro(resposta):
    assert resposta.status_code in (404, 410)
    assert resposta.json()["detalhe"]


@then("nenhuma conta adicional é criada")
def nenhuma_conta_adicional():
    assert Usuario.objects.filter(email=EMAIL_CONVIDADO).count() == 1


# --- Cenário 3: Primeiro acesso após aceite ---


@given("que um convidado ativou sua conta pelo convite", target_fixture="convite")
def convidado_ativou_conta(client):
    contato = _criar_convite()
    resposta = _aceitar(client, contato.token_convite)
    assert resposta.status_code == 201
    return contato


@when("ele realiza login na plataforma", target_fixture="resposta_login")
def realizar_login(client):
    return client.post(
        "/api/auth/login/",
        {"email": EMAIL_CONVIDADO, "senha": SENHA_VALIDA},
    )


@then("a autenticação é bem-sucedida")
def autenticacao_bem_sucedida(resposta_login):
    assert resposta_login.status_code == 200
    assert resposta_login.json()["token"]


@then("a organização de origem do convite aparece em seu contexto")
def organizacao_no_contexto(convite):
    """Contexto do usuário = seus vínculos organizacionais ativos (USR)."""
    usuario = Usuario.objects.get(email=EMAIL_CONVIDADO)
    vinculos = usuario.vinculos_organizacionais.filter(estado=VinculoOrganizacao.Estado.ATIVO)
    assert vinculos.filter(organizacao=convite.organizacao).exists()


# --- Testes unitários: GET do convite ---


def test_get_convite_retorna_dados_minimos_com_email_mascarado(client):
    contato = _criar_convite()

    resposta = client.get(url_convite(contato.token_convite))

    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["organizacao"] == "Clínica Sintética"
    assert dados["email"] == "c***@example.com"
    assert EMAIL_CONVIDADO not in str(dados)
    assert CNPJ_VALIDO not in str(dados)
    assert set(dados) == {"organizacao", "email"}


def test_get_convite_inexistente_retorna_404(client):
    resposta = client.get(url_convite(uuid.uuid4()))

    assert resposta.status_code == 404
    assert resposta.json()["detalhe"] == "Convite não encontrado."


def test_get_convite_utilizado_retorna_410(client):
    contato = _criar_convite()
    _aceitar(client, contato.token_convite)

    resposta = client.get(url_convite(contato.token_convite))

    assert resposta.status_code == 410
    assert resposta.json()["detalhe"] == "Convite já utilizado."


# --- Testes unitários: validações do aceite ---


def test_aceite_senha_curta_rejeitada_sem_criar_nada(client):
    contato = _criar_convite()

    resposta = client.post(
        url_aceite(contato.token_convite),
        {"nome": "Responsável Sintético", "senha": "abc", "confirmacao_senha": "abc"},
    )

    assert resposta.status_code == 400
    assert not Usuario.objects.filter(email=EMAIL_CONVIDADO).exists()
    contato.refresh_from_db()
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO


def test_aceite_confirmacao_divergente_rejeitada(client):
    contato = _criar_convite()

    resposta = client.post(
        url_aceite(contato.token_convite),
        {
            "nome": "Responsável Sintético",
            "senha": SENHA_VALIDA,
            "confirmacao_senha": "outra-senha-divergente-1",
        },
    )

    assert resposta.status_code == 400
    assert "confirmacao_senha" in resposta.json()
    assert not Usuario.objects.filter(email=EMAIL_CONVIDADO).exists()


def test_aceite_token_inexistente_retorna_404_sem_criar_nada(client):
    resposta = client.post(
        url_aceite(uuid.uuid4()),
        {"nome": "Responsável Sintético", "senha": SENHA_VALIDA, "confirmacao_senha": SENHA_VALIDA},
    )

    assert resposta.status_code == 404
    assert Usuario.objects.count() == 0
    assert VinculoOrganizacao.objects.count() == 0


def test_email_do_convite_nao_e_alteravel_no_aceite(client):
    contato = _criar_convite()

    resposta = client.post(
        url_aceite(contato.token_convite),
        {
            "nome": "Responsável Sintético",
            "senha": SENHA_VALIDA,
            "confirmacao_senha": SENHA_VALIDA,
            "email": "invasor@example.com",
        },
    )

    assert resposta.status_code == 201
    assert not Usuario.objects.filter(email="invasor@example.com").exists()
    assert Usuario.objects.get().email == EMAIL_CONVIDADO


def test_aceite_cria_usuario_com_nome_e_organizacao_na_resposta(client):
    contato = _criar_convite()

    resposta = _aceitar(client, contato.token_convite)

    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["organizacao"] == "Clínica Sintética"
    assert dados["conta_existente"] is False
    assert "senha" not in str(dados) and EMAIL_CONVIDADO not in str(dados)
    usuario = Usuario.objects.get(email=EMAIL_CONVIDADO)
    assert usuario.get_full_name() == "Responsável Sintético"


# --- Convite para e-mail já cadastrado ---


def test_aceite_com_email_existente_vincula_conta_sem_trocar_senha(client):
    usuario = Usuario.objects.create_user(
        username="existente@example.com",
        email=EMAIL_CONVIDADO,
        password="senha-original-antiga-1",
        first_name="Nome Original",
    )
    contato = _criar_convite()
    usuarios_antes = Usuario.objects.count()

    resposta = _aceitar(client, contato.token_convite)

    assert resposta.status_code == 200
    assert resposta.json()["conta_existente"] is True
    assert Usuario.objects.count() == usuarios_antes
    usuario.refresh_from_db()
    assert usuario.check_password("senha-original-antiga-1"), "senha não pode ser redefinida"
    assert usuario.first_name == "Nome Original"
    assert VinculoOrganizacao.objects.filter(
        usuario=usuario, organizacao=contato.organizacao
    ).exists()
    contato.refresh_from_db()
    assert contato.estado == ContatoOrganizacao.Estado.VALIDADO


def test_aceite_com_email_existente_preserva_login_original(client):
    Usuario.objects.create_user(
        username="existente@example.com",
        email=EMAIL_CONVIDADO,
        password="senha-original-antiga-1",
    )
    contato = _criar_convite()
    _aceitar(client, contato.token_convite)

    resposta = client.post(
        "/api/auth/login/",
        {"email": EMAIL_CONVIDADO, "senha": "senha-original-antiga-1"},
    )

    assert resposta.status_code == 200
    assert resposta.json()["token"]


# --- Atomicidade ---


def test_falha_no_vinculo_reverte_criacao_do_usuario(client, monkeypatch):
    contato = _criar_convite()

    def falhar(*args, **kwargs):
        raise RuntimeError("Falha sintética no vínculo")

    monkeypatch.setattr(VinculoOrganizacao.objects, "get_or_create", falhar)

    with pytest.raises(RuntimeError, match="Falha sintética no vínculo"):
        _aceitar(client, contato.token_convite)

    assert not Usuario.objects.filter(email=EMAIL_CONVIDADO).exists()
    assert VinculoOrganizacao.objects.count() == 0
    contato.refresh_from_db()
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO


def test_aceite_concorrente_nao_duplica_usuario(client):
    contato = _criar_convite()
    primeira = _aceitar(client, contato.token_convite)
    segunda = _aceitar(client, contato.token_convite)

    assert primeira.status_code == 201
    assert segunda.status_code == 410
    assert Usuario.objects.filter(email=EMAIL_CONVIDADO).count() == 1
    assert VinculoOrganizacao.objects.count() == 1
    assert Organizacao.objects.count() == 1


# --- Testes de borda adicionados pelo QA ---


@pytest.mark.django_db(transaction=True)
def test_aceite_simultaneo_real_nao_duplica_conta_nem_vinculo():
    """Duas requisições simultâneas ao mesmo token: apenas uma pode consumir o convite."""
    # Testes transacionais rodam ao final da suíte; o teste de migração de
    # `test_cadastro_organizacao.py` deixa o schema propositalmente em 0003.
    # Restaura o estado migrado antes de exercitar a concorrência real.
    call_command("migrate", interactive=False, verbosity=0)
    contato = _criar_convite()
    barreira = threading.Barrier(2)
    respostas = []

    def aceitar_em_thread():
        try:
            cliente_thread = Client()
            barreira.wait()
            resposta = cliente_thread.post(
                url_aceite(contato.token_convite),
                {
                    "nome": "Responsável Sintético",
                    "senha": SENHA_VALIDA,
                    "confirmacao_senha": SENHA_VALIDA,
                },
            )
            respostas.append(resposta.status_code)
        finally:
            connections.close_all()

    threads = [threading.Thread(target=aceitar_em_thread) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
        assert not thread.is_alive()

    assert sorted(respostas) == [201, 410]
    assert Usuario.objects.filter(email=EMAIL_CONVIDADO).count() == 1
    assert VinculoOrganizacao.objects.count() == 1
    contato.refresh_from_db()
    assert contato.estado == ContatoOrganizacao.Estado.VALIDADO


def test_aceite_com_vinculo_inativo_existente_deixa_vinculo_ativo(client):
    """Conta existente com vínculo inativo não pode ser informada como ativada sem acesso ativo."""
    usuario = Usuario.objects.create_user(
        username="inativo@example.com",
        email=EMAIL_CONVIDADO,
        password="senha-original-antiga-1",
    )
    contato = _criar_convite()
    VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=contato.organizacao,
        estado=VinculoOrganizacao.Estado.INATIVO,
        perfil="Perfil anterior",
    )

    resposta = _aceitar(client, contato.token_convite)

    assert resposta.status_code in (200, 201)
    vinculo = VinculoOrganizacao.objects.get(usuario=usuario, organizacao=contato.organizacao)
    assert vinculo.estado == VinculoOrganizacao.Estado.ATIVO
    assert vinculo.perfil == "Perfil anterior"


def test_aceite_nome_acima_do_limite_do_usuario_e_rejeitado_sem_erro_500(client):
    """Entrada acima do limite persistido deve virar 400, mantendo o convite pendente."""
    contato = _criar_convite()
    client.raise_request_exception = False

    resposta = client.post(
        url_aceite(contato.token_convite),
        {
            "nome": "N" * 151,
            "senha": SENHA_VALIDA,
            "confirmacao_senha": SENHA_VALIDA,
        },
    )

    assert resposta.status_code == 400
    assert "nome" in resposta.json()
    assert not Usuario.objects.filter(email=EMAIL_CONVIDADO).exists()
    contato.refresh_from_db()
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO


def test_aceite_ignora_organizacao_injetada_no_payload(client):
    """O token define a organização no servidor; o cliente não pode escolher outra."""
    contato = _criar_convite()
    outra_organizacao = Organizacao.objects.create(
        documento="04252011000110",
        nome="Organização Sintética Injetada",
    )

    resposta = client.post(
        url_aceite(contato.token_convite),
        {
            "nome": "Responsável Sintético",
            "senha": SENHA_VALIDA,
            "confirmacao_senha": SENHA_VALIDA,
            "organizacao": outra_organizacao.pk,
            "organizacao_id": outra_organizacao.pk,
        },
    )

    assert resposta.status_code == 201
    usuario = Usuario.objects.get(email=EMAIL_CONVIDADO)
    assert VinculoOrganizacao.objects.filter(
        usuario=usuario, organizacao=contato.organizacao
    ).exists()
    assert not VinculoOrganizacao.objects.filter(
        usuario=usuario, organizacao=outra_organizacao
    ).exists()
