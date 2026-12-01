"""Step definitions dos cenários de cadastro de organização."""

from decimal import Decimal
from uuid import UUID

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from pytest_bdd import given, parsers, scenarios, then, when

from apps.comum.integracoes.notificacao import (
    CanalNotificacao,
    NotificacaoSimulada,
    obter_canal_notificacao,
)
from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao, Unidade
from apps.organizacoes.modelos_planos import Plano
from apps.organizacoes.servicos import cadastrar_organizacao

scenarios("features/cadastro_organizacao.feature")

pytestmark = pytest.mark.django_db

CNPJ_VALIDO = "11222333000181"
CPF_VALIDO = "52998224725"
EMAIL_RESPONSAVEL = "responsavel.sintetico@example.com"


@pytest.fixture(autouse=True)
def canal():
    notificacao = obter_canal_notificacao()
    assert isinstance(notificacao, NotificacaoSimulada)
    notificacao.envios.clear()
    return notificacao


def _cadastrar(documento=CNPJ_VALIDO, natureza=Organizacao.NaturezaContratual.JURIDICA):
    return cadastrar_organizacao(
        documento=documento,
        natureza=natureza,
        nome="Clínica Sintética",
        nome_unidade="Unidade Matriz",
        nome_responsavel="Responsável Sintético",
        email_responsavel=EMAIL_RESPONSAVEL,
    )


# --- Contexto ---


@given("que existe um plano comercial ativo disponível para contratação", target_fixture="plano")
def plano_disponivel():
    return Plano.objects.create(nome="Plano Sintético", preco_base=Decimal("100.00"))


# --- Cadastro público válido ---


@when(
    "um visitante envia o cadastro público com CNPJ válido, dados da organização, "
    "primeira unidade e responsável",
    target_fixture="organizacao",
)
def cadastro_publico_valido():
    return _cadastrar()


@then("a organização é criada com identificação pelo CNPJ informado")
def organizacao_criada_com_cnpj(organizacao):
    assert organizacao.pk is not None
    assert organizacao.documento == CNPJ_VALIDO


@then("a primeira unidade é criada vinculada à organização")
def primeira_unidade_vinculada(organizacao):
    unidade = Unidade.objects.get(organizacao=organizacao)
    assert unidade.nome == "Unidade Matriz"


@then("o responsável inicial é registrado")
def responsavel_registrado(organizacao):
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)
    assert contato.email == EMAIL_RESPONSAVEL


@then("um convite de acesso é disparado ao responsável pelo canal de notificação configurado")
def convite_disparado(canal):
    assert len(canal.envios) == 1
    envio = canal.envios[0]
    assert envio.destinatario == EMAIL_RESPONSAVEL


@then("o responsável não recebe acesso administrativo antes de validar sua identidade")
def responsavel_sem_acesso(organizacao):
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO


# --- Cadastro administrativo ---


@given(
    "que um administrador da plataforma registra uma organização com CNPJ válido, "
    "unidade e responsável",
    target_fixture="organizacao",
)
def cadastro_administrativo():
    return _cadastrar()


@then("a organização é criada com a primeira unidade e o responsável")
def organizacao_com_unidade_e_responsavel(organizacao):
    assert Unidade.objects.filter(organizacao=organizacao).count() == 1
    assert ContatoOrganizacao.objects.filter(organizacao=organizacao).count() == 1


@then("o convite é disparado ao responsável")
def convite_disparado_simples(canal):
    assert any(envio.destinatario == EMAIL_RESPONSAVEL for envio in canal.envios)


# --- Profissional autônomo ---


@when(
    "um visitante envia o cadastro com natureza contratual de profissional autônomo e CPF válido",
    target_fixture="organizacao",
)
def cadastro_autonomo_cpf():
    return _cadastrar(documento=CPF_VALIDO, natureza=Organizacao.NaturezaContratual.AUTONOMO)


@then("a organização é criada com identificação pelo CPF informado")
def organizacao_criada_com_cpf(organizacao):
    assert organizacao.pk is not None
    assert organizacao.documento == CPF_VALIDO
    assert organizacao.natureza == Organizacao.NaturezaContratual.AUTONOMO


# --- Documento inválido ---


@when("um visitante envia o cadastro com CNPJ inválido", target_fixture="erro")
def cadastro_cnpj_invalido():
    with pytest.raises(ValidationError) as erro:
        _cadastrar(documento="11222333000100")
    return erro.value


@then("o cadastro é rejeitado com erro de validação")
def rejeitado_erro_validacao(erro):
    assert "documento" in erro.message_dict


@then("nenhuma organização é criada")
def nenhuma_organizacao_criada():
    assert Organizacao.objects.count() == 0


# --- Documento duplicado ---


@given(parsers.parse('que existe uma organização cadastrada com o CNPJ "{documento}"'))
def organizacao_ja_cadastrada(documento):
    Organizacao.objects.create(documento=documento, nome="Clínica Já Cadastrada")


@when(
    parsers.parse('um visitante envia o cadastro com o CNPJ "{documento}"'),
    target_fixture="erro",
)
def cadastro_documento_duplicado(documento):
    with pytest.raises(ValidationError) as erro:
        _cadastrar(documento=documento)
    return erro.value


@then("o cadastro é rejeitado com erro de duplicidade")
def rejeitado_erro_duplicidade(erro):
    assert "documento" in erro.message_dict
    assert Organizacao.objects.count() == 1


# --- Testes unitários ---


def test_canal_notificacao_configuravel_via_settings(settings):
    class CanalAlternativo(NotificacaoSimulada):
        pass

    CanalAlternativo.__module__ = __name__
    globals()["CanalAlternativo"] = CanalAlternativo
    settings.CANAL_NOTIFICACAO = f"{__name__}.CanalAlternativo"
    try:
        assert isinstance(obter_canal_notificacao(), CanalAlternativo)
    finally:
        del globals()["CanalAlternativo"]


def test_duplicidade_rejeitada_antes_de_disparar_convite(canal):
    Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clínica Existente")

    with pytest.raises(ValidationError):
        _cadastrar()

    assert canal.envios == []
    assert Unidade.objects.count() == 0
    assert ContatoOrganizacao.objects.count() == 0


def test_cadastro_completo_em_uma_transacao(canal):
    organizacao = _cadastrar()

    assert Organizacao.objects.filter(pk=organizacao.pk).exists()
    assert Unidade.objects.filter(organizacao=organizacao).count() == 1
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)
    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO
    assert len(canal.envios) == 1
    envio = canal.envios[0]
    assert contato.email in envio.conteudo or envio.destinatario == contato.email


# --- Bordas adicionadas pelo QA ---


def test_servico_aceita_abstracao_independente_da_simulada(settings, monkeypatch):
    class CanalIndependente(CanalNotificacao):
        def __init__(self):
            self.destinatarios = []

        def enviar(self, destinatario, assunto, conteudo):
            self.destinatarios.append(destinatario)

    monkeypatch.setitem(globals(), "CanalIndependente", CanalIndependente)
    settings.CANAL_NOTIFICACAO = f"{__name__}.CanalIndependente"
    organizacao = _cadastrar()
    canal_independente = obter_canal_notificacao()

    assert not isinstance(canal_independente, NotificacaoSimulada)
    assert canal_independente.destinatarios == [EMAIL_RESPONSAVEL]
    assert Organizacao.objects.filter(pk=organizacao.pk).exists()


def test_falha_real_na_unidade_reverte_organizacao(canal):
    with pytest.raises(IntegrityError):
        cadastrar_organizacao(
            documento=CNPJ_VALIDO,
            nome="Clínica Sintética",
            nome_unidade=None,
            nome_responsavel="Responsável Sintético",
            email_responsavel=EMAIL_RESPONSAVEL,
        )

    assert Organizacao.objects.count() == 0
    assert Unidade.objects.count() == 0
    assert ContatoOrganizacao.objects.count() == 0
    assert canal.envios == []


def test_falha_no_convite_essencial_reverte_cadastro(canal, monkeypatch):
    def falhar_envio(*, destinatario, assunto, conteudo):
        assert destinatario == EMAIL_RESPONSAVEL
        assert assunto
        assert conteudo
        raise RuntimeError("Falha sintética no canal externo")

    monkeypatch.setattr(canal, "enviar", falhar_envio)
    with pytest.raises(RuntimeError, match="Falha sintética no canal externo"):
        _cadastrar()

    assert Organizacao.objects.count() == 0
    assert Unidade.objects.count() == 0
    assert ContatoOrganizacao.objects.count() == 0
    assert canal.envios == []


def test_responsavel_pendente_nao_cria_usuario_administrativo():
    usuarios_antes = get_user_model().objects.count()
    organizacao = _cadastrar()
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)

    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO
    assert get_user_model().objects.count() == usuarios_antes
    assert not get_user_model().objects.filter(email=EMAIL_RESPONSAVEL).exists()


def test_convite_tem_destinatario_assunto_e_identificador_sem_documento(canal):
    organizacao = _cadastrar()
    assert len(canal.envios) == 1
    envio = canal.envios[0]

    assert envio.destinatario == EMAIL_RESPONSAVEL
    assert envio.assunto == "Convite de acesso à plataforma"
    assert organizacao.documento not in envio.conteudo
    assert str(organizacao.pk) in envio.conteudo, "Convite sem identificador da organização"


def test_duplicidade_formatada_nao_persiste_nem_envia(canal):
    organizacao = _cadastrar()
    canal.envios.clear()

    with pytest.raises(ValidationError, match="Já existe organização"):
        _cadastrar(documento="11.222.333/0001-81")

    assert list(Organizacao.objects.values_list("pk", flat=True)) == [organizacao.pk]
    assert Unidade.objects.count() == 1
    assert ContatoOrganizacao.objects.count() == 1
    assert canal.envios == []


def test_token_persistido_aleatorio_no_convite_sem_exposicao_no_retorno_ou_logs(canal, caplog):
    organizacao = _cadastrar()
    contato = ContatoOrganizacao.objects.get(organizacao=organizacao)
    token = contato.token_convite
    contato.refresh_from_db()

    assert isinstance(token, UUID)
    assert token.version == 4
    assert contato.token_convite == token
    assert str(token) in canal.envios[0].conteudo
    assert not hasattr(organizacao, "token_convite")
    assert str(token) not in caplog.text
    assert EMAIL_RESPONSAVEL not in caplog.text
    assert CNPJ_VALIDO not in caplog.text


def test_tokens_distintos_e_unicidade_imposta_pelo_banco():
    organizacao = _cadastrar()
    primeiro = ContatoOrganizacao.objects.get(organizacao=organizacao)
    segundo = ContatoOrganizacao.objects.create(
        organizacao=organizacao, nome="Outro Sintético", email="outro@example.com"
    )

    assert primeiro.token_convite != segundo.token_convite
    with pytest.raises(IntegrityError), transaction.atomic():
        ContatoOrganizacao.objects.filter(pk=segundo.pk).update(
            token_convite=primeiro.token_convite
        )
    segundo.refresh_from_db()
    assert segundo.token_convite != primeiro.token_convite


@pytest.mark.django_db(transaction=True)
def test_migration_token_preserva_multiplos_contatos_existentes():
    anterior = [("organizacoes", "0002_planos")]
    atual = [("organizacoes", "0003_contato_token_convite")]
    executor = MigrationExecutor(connection)
    executor.migrate(anterior)
    modelos = executor.loader.project_state(anterior).apps
    organizacoes = modelos.get_model("organizacoes", "Organizacao")
    contatos = modelos.get_model("organizacoes", "ContatoOrganizacao")
    organizacao = organizacoes.objects.create(documento=CNPJ_VALIDO, nome="Clínica Sintética")
    for indice in range(2):
        contatos.objects.create(
            organizacao=organizacao,
            nome=f"Responsável Sintético {indice}",
            email=f"sintetico{indice}@example.com",
        )
    try:
        MigrationExecutor(connection).migrate(atual)
        tokens = list(ContatoOrganizacao.objects.values_list("token_convite", flat=True))
        assert len(tokens) == 2
        assert len(set(tokens)) == 2
        assert all(token.version == 4 for token in tokens)
    finally:
        # Limpa somente o banco de teste e restaura o esquema mesmo se a migration falhar.
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM organization_contacts")
        MigrationExecutor(connection).migrate(atual)
