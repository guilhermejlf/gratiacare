"""Testes e step definitions de perfis, permissões e permissões individuais."""

import pytest
from django.contrib.admin.models import ADDITION, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from pytest_bdd import given, scenario, then, when

from apps.organizacoes.modelos import Organizacao
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_permissoes import (
    Perfil,
    PerfilPermissao,
    Permissao,
    PermissaoIndividual,
    permissoes_efetivas,
    resolver_perfil,
    usuario_pode,
)
from apps.usuarios.modelos_vinculos import VinculoOrganizacao
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

CNPJ_SINTETICO = "11222333000181"

NOMES_PREDEFINIDOS = [
    "Proprietário",
    "Administrador",
    "Médico",
    "Recepcionista",
    "Financeiro",
    "Administrador SaaS",
]


def criar_organizacao(
    nome: str = "Clínica Sintética",
    documento: str = CNPJ_SINTETICO,
) -> Organizacao:
    return Organizacao.objects.create(documento=documento, nome=nome)


def criar_usuario(email: str, username: str) -> Usuario:
    return Usuario.objects.create_user(
        username=username,
        email=email,
        password="senha-sintetica-123",
    )


def criar_vinculo(organizacao: Organizacao, email: str, username: str, perfil: str):
    usuario = criar_usuario(email, username)
    return VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao,
        perfil=perfil,
    )


# --- BDD: perfis predefinidos como modelos iniciais ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Perfis predefinidos disponíveis como modelos iniciais",
)
def test_bdd_perfis_predefinidos():
    pass


@given("que a plataforma foi inicializada")
def plataforma_inicializada():
    carregar_dados_iniciais()


@then(
    "existem perfis predefinidos: Proprietário, Administrador, Médico, "
    "Recepcionista, Financeiro e Administrador SaaS"
)
def perfis_predefinidos_existem():
    for nome in NOMES_PREDEFINIDOS:
        assert Perfil.objects.filter(
            nome=nome,
            tipo=Perfil.Tipo.PREDEFINIDO,
            organizacao__isnull=True,
            ativo=True,
        ).exists(), nome


@then("cada perfil possui um conjunto inicial de permissões por módulo e operação")
def perfis_possuem_permissoes_iniciais():
    for nome in NOMES_PREDEFINIDOS:
        perfil = Perfil.objects.get(nome=nome, organizacao__isnull=True)
        codigos = perfil.codigos_permissoes()
        assert codigos, nome
        for codigo in codigos:
            assert "." in codigo
            assert Permissao.objects.filter(codigo=codigo).exists()


# --- BDD: perfil personalizado ---


@scenario("features/perfis_e_permissoes.feature", "Administrador cria perfil personalizado")
def test_bdd_perfil_personalizado():
    pass


@given("que um administrador está autenticado na organização", target_fixture="contexto")
def administrador_na_organizacao():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    return {"organizacao": organizacao}


@when(
    "ele cria um perfil personalizado com permissões selecionadas",
    target_fixture="perfil_personalizado",
)
def criar_perfil_personalizado(contexto):
    perfil = Perfil.objects.create(
        nome="Auxiliar de Recepção",
        tipo=Perfil.Tipo.PERSONALIZADO,
        organizacao=contexto["organizacao"],
    )
    for codigo in ["recepcao.visualizar", "recepcao.cadastrar"]:
        PerfilPermissao.objects.create(
            perfil=perfil,
            permissao=Permissao.objects.get(codigo=codigo),
        )
    return perfil


@then("o perfil é registrado na organização")
def perfil_registrado_na_organizacao(perfil_personalizado, contexto):
    assert perfil_personalizado.pk is not None
    assert perfil_personalizado.organizacao == contexto["organizacao"]
    assert perfil_personalizado.tipo == Perfil.Tipo.PERSONALIZADO
    assert perfil_personalizado.codigos_permissoes() == {
        "recepcao.visualizar",
        "recepcao.cadastrar",
    }


@then("pode ser atribuído a vínculos de usuários")
def perfil_atribuivel_a_vinculos(perfil_personalizado, contexto):
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "auxiliar.sintetico@example.com",
        "usuario-auxiliar",
        perfil="Auxiliar de Recepção",
    )
    assert resolver_perfil(vinculo) == perfil_personalizado
    assert permissoes_efetivas(vinculo) == {"recepcao.visualizar", "recepcao.cadastrar"}


# --- BDD: verificação de permissão no backend ---


@scenario("features/perfis_e_permissoes.feature", "Permissão é verificada no backend")
def test_bdd_permissao_verificada_no_backend():
    pass


@given(
    "que um usuário sem permissão de editar no módulo financeiro",
    target_fixture="contexto",
)
def usuario_sem_permissao_financeiro():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "recepcao.sintetico@example.com",
        "usuario-recepcao",
        perfil="Recepcionista",
    )
    return {"vinculo": vinculo}


@when("ele tenta executar a operação de edição no financeiro")
def tentar_edicao_no_financeiro(contexto):
    contexto["resultado"] = usuario_pode(contexto["vinculo"], "financeiro.editar")


@then("o backend nega a operação com erro de permissão")
def backend_nega_operacao(contexto):
    assert contexto["resultado"] is False


# --- BDD: permissão individual adicional ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Permissões individuais adicionais ampliam o perfil",
)
def test_bdd_permissao_individual_adicional():
    pass


@given("que um recepcionista sem acesso a recebimentos", target_fixture="contexto")
def recepcionista_sem_recebimentos():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "recepcao.adicional@example.com",
        "usuario-recepcao-adicional",
        perfil="Recepcionista",
    )
    assert not usuario_pode(vinculo, "financeiro.receber")
    return {"vinculo": vinculo}


@when("o administrador concede a permissão individual de receber pagamentos")
def conceder_permissao_individual_receber(contexto):
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="financeiro.receber"),
        tipo=PermissaoIndividual.Tipo.ADICIONAL,
    )


@then("o usuário passa a poder executar apenas essa operação financeira")
def usuario_pode_apenas_receber(contexto):
    vinculo = contexto["vinculo"]
    assert usuario_pode(vinculo, "financeiro.receber")


@then("continua sem acesso integral ao financeiro")
def sem_acesso_integral_ao_financeiro(contexto):
    vinculo = contexto["vinculo"]
    for codigo in [
        "financeiro.visualizar",
        "financeiro.editar",
        "financeiro.estornar",
        "financeiro.fechar_caixa",
    ]:
        assert not usuario_pode(vinculo, codigo), codigo


# --- BDD: permissão individual restritiva ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Permissões individuais restritivas limitam o perfil",
)
def test_bdd_permissao_individual_restritiva():
    pass


@given(
    "que um usuário com perfil que permite cancelar atendimentos",
    target_fixture="contexto",
)
def usuario_com_cancelamento():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "restritiva.sintetico@example.com",
        "usuario-restritiva",
        perfil="Recepcionista",
    )
    assert usuario_pode(vinculo, "recepcao.cancelar")
    return {"vinculo": vinculo}


@when("o administrador aplica restrição individual nessa operação")
def aplicar_restricao_individual(contexto):
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="recepcao.cancelar"),
        tipo=PermissaoIndividual.Tipo.RESTRITIVA,
    )


@then("o usuário perde a capacidade de cancelar atendimentos")
def usuario_perde_cancelamento(contexto):
    assert not usuario_pode(contexto["vinculo"], "recepcao.cancelar")


@then("as demais permissões do perfil permanecem")
def demais_permissoes_permanecem(contexto):
    vinculo = contexto["vinculo"]
    for codigo in ["recepcao.visualizar", "recepcao.cadastrar", "recepcao.editar"]:
        assert usuario_pode(vinculo, codigo), codigo


# --- BDD: prontuário exige permissão clínica ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Acesso ao prontuário exige permissão clínica específica",
)
def test_bdd_prontuario_exige_permissao_clinica():
    pass


@given("que um usuário sem permissão clínica de prontuário", target_fixture="contexto")
def usuario_sem_permissao_clinica():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "financeiro.sintetico@example.com",
        "usuario-financeiro",
        perfil="Financeiro",
    )
    return {"vinculo": vinculo}


@when("ele tenta acessar o prontuário de um paciente")
def tentar_acesso_prontuario(contexto):
    contexto["resultado"] = usuario_pode(contexto["vinculo"], "prontuario.visualizar")


@then("o backend nega o acesso")
def backend_nega_acesso_prontuario(contexto):
    assert contexto["resultado"] is False


# --- BDD: restrição obrigatória não contornável ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Perfil personalizado não contorna restrições obrigatórias",
)
def test_bdd_restricao_obrigatoria():
    pass


@given(
    "que existe uma restrição obrigatória de segurança na plataforma",
    target_fixture="contexto",
)
def restricao_obrigatoria_existe():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    permissao = Permissao.objects.get(codigo="plataforma.administrar")
    assert permissao.restricao_obrigatoria is True
    return {"organizacao": organizacao, "permissao": permissao}


@when("um administrador tenta criar perfil personalizado que a viole")
def tentar_perfil_personalizado_violador(contexto):
    perfil = Perfil.objects.create(
        nome="Perfil Invasor",
        tipo=Perfil.Tipo.PERSONALIZADO,
        organizacao=contexto["organizacao"],
    )
    contexto["perfil"] = perfil
    try:
        PerfilPermissao.objects.create(perfil=perfil, permissao=contexto["permissao"])
        contexto["erro"] = None
    except ValidationError as exc:
        contexto["erro"] = exc


@then("a operação é rejeitada ou a restrição prevalece no uso")
def operacao_rejeitada(contexto):
    assert contexto["erro"] is not None
    assert not PerfilPermissao.objects.filter(
        perfil=contexto["perfil"],
        permissao=contexto["permissao"],
    ).exists()
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "invasor.sintetico@example.com",
        "usuario-invasor",
        perfil="Perfil Invasor",
    )
    assert not usuario_pode(vinculo, "plataforma.administrar")


# --- BDD: histórico de operações preservado ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Alteração de permissões não altera histórico de operações",
)
def test_bdd_historico_preservado():
    pass


@given(
    "que um usuário executou operações registradas com determinado perfil",
    target_fixture="contexto",
)
def usuario_com_operacoes_registradas():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "historico.sintetico@example.com",
        "usuario-historico",
        perfil="Recepcionista",
    )
    registro = LogEntry.objects.create(
        user=vinculo.usuario,
        content_type_id=ContentType.objects.get_for_model(Organizacao).pk,
        object_id=organizacao.pk,
        object_repr=organizacao.nome,
        action_flag=ADDITION,
        change_message="Operação sintética registrada em teste.",
    )
    return {"vinculo": vinculo, "registro": registro, "organizacao": organizacao}


@when("suas permissões são alteradas")
def alterar_permissoes(contexto):
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="recepcao.cancelar"),
        tipo=PermissaoIndividual.Tipo.RESTRITIVA,
    )
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="financeiro.receber"),
        tipo=PermissaoIndividual.Tipo.ADICIONAL,
    )


@then("os registros históricos das operações anteriores permanecem inalterados")
def historico_permanece_inalterado(contexto):
    registro = LogEntry.objects.get(pk=contexto["registro"].pk)
    assert registro.user == contexto["vinculo"].usuario
    assert registro.change_message == "Operação sintética registrada em teste."
    assert registro.action_flag == ADDITION


# --- BDD: profissão não determina permissões ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Profissão não determina permissões automaticamente",
)
def test_bdd_profissao_nao_determina():
    pass


@given("que dois profissionais da mesma categoria na organização", target_fixture="contexto")
def dois_profissionais_mesma_categoria():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo_a = criar_vinculo(
        organizacao,
        "profissional.a@example.com",
        "usuario-profissional-a",
        perfil="Médico",
    )
    vinculo_b = criar_vinculo(
        organizacao,
        "profissional.b@example.com",
        "usuario-profissional-b",
        perfil="Recepcionista",
    )
    return {"vinculo_a": vinculo_a, "vinculo_b": vinculo_b}


@when("recebem perfis de acesso diferentes")
def perfis_diferentes_atribuidos(contexto):
    assert contexto["vinculo_a"].perfil != contexto["vinculo_b"].perfil


@then("possuem permissões diferentes apesar da mesma categoria profissional")
def permissoes_diferentes_mesma_categoria(contexto):
    efetivas_a = permissoes_efetivas(contexto["vinculo_a"])
    efetivas_b = permissoes_efetivas(contexto["vinculo_b"])
    assert efetivas_a != efetivas_b
    assert "prontuario.visualizar" in efetivas_a
    assert "prontuario.visualizar" not in efetivas_b


# --- Testes unitários ---


def test_seed_idempotente_nao_duplica_catalogo_nem_perfis():
    carregar_dados_iniciais()
    total_permissoes = Permissao.objects.count()
    total_perfis = Perfil.objects.count()

    carregar_dados_iniciais()

    assert Permissao.objects.count() == total_permissoes
    assert Perfil.objects.count() == total_perfis
    assert total_permissoes > 0
    assert PerfilPermissao.objects.count() > 0


def test_catalogo_contem_operacoes_financeiras_exigidas():
    carregar_dados_iniciais()
    for operacao in [
        "visualizar",
        "cadastrar",
        "editar",
        "cancelar",
        "receber",
        "estornar",
        "fechar_caixa",
        "exportar",
    ]:
        assert Permissao.objects.filter(codigo=f"financeiro.{operacao}").exists(), operacao


def test_recepcionista_nao_tem_acesso_integral_ao_financeiro():
    carregar_dados_iniciais()
    perfil = Perfil.objects.get(nome="Recepcionista", organizacao__isnull=True)
    assert not any(codigo.startswith("financeiro.") for codigo in perfil.codigos_permissoes())


def test_prontuario_restrito_a_perfis_clinicos():
    carregar_dados_iniciais()
    for nome in ["Recepcionista", "Financeiro", "Administrador", "Administrador SaaS"]:
        perfil = Perfil.objects.get(nome=nome, organizacao__isnull=True)
        assert not any(
            codigo.startswith("prontuario.") for codigo in perfil.codigos_permissoes()
        ), nome
    medico = Perfil.objects.get(nome="Médico", organizacao__isnull=True)
    assert "prontuario.visualizar" in medico.codigos_permissoes()


def test_proprietario_cobre_todas_operacoes_da_organizacao():
    carregar_dados_iniciais()
    proprietario = Perfil.objects.get(nome="Proprietário", organizacao__isnull=True)
    codigos = proprietario.codigos_permissoes()
    assert "financeiro.receber" in codigos
    assert "financeiro.fechar_caixa" in codigos
    assert "usuarios.cadastrar" in codigos
    assert "plataforma.administrar" not in codigos


def test_administrador_sem_financeiro_irrestrito():
    carregar_dados_iniciais()
    administrador = Perfil.objects.get(nome="Administrador", organizacao__isnull=True)
    codigos = administrador.codigos_permissoes()
    assert "financeiro.visualizar" in codigos
    for negado in ["financeiro.receber", "financeiro.estornar", "financeiro.fechar_caixa"]:
        assert negado not in codigos, negado


def test_perfil_personalizado_exige_organizacao():
    carregar_dados_iniciais()
    with pytest.raises(ValidationError):
        Perfil.objects.create(nome="Sem Organização", tipo=Perfil.Tipo.PERSONALIZADO)
    assert not Perfil.objects.filter(nome="Sem Organização").exists()


def test_perfil_predefinido_nao_aceita_organizacao():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    with pytest.raises(ValidationError):
        Perfil.objects.create(
            nome="Predefinido Inválido",
            tipo=Perfil.Tipo.PREDEFINIDO,
            organizacao=organizacao,
        )
    assert not Perfil.objects.filter(nome="Predefinido Inválido").exists()


def test_permissoes_do_perfil_sao_configuraveis():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    perfil = Perfil.objects.create(
        nome="Configurável",
        tipo=Perfil.Tipo.PERSONALIZADO,
        organizacao=organizacao,
    )
    permissao = Permissao.objects.get(codigo="recepcao.visualizar")
    vinculo_permissao = PerfilPermissao.objects.create(perfil=perfil, permissao=permissao)
    assert perfil.codigos_permissoes() == {"recepcao.visualizar"}

    vinculo_permissao.delete()
    assert perfil.codigos_permissoes() == set()


def test_adicional_individual_nao_concede_restricao_obrigatoria():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "restricao.adicional@example.com",
        "usuario-restricao-adicional",
        perfil="Recepcionista",
    )
    with pytest.raises(ValidationError):
        PermissaoIndividual.objects.create(
            vinculo=vinculo,
            permissao=Permissao.objects.get(codigo="plataforma.administrar"),
            tipo=PermissaoIndividual.Tipo.ADICIONAL,
        )
    assert not usuario_pode(vinculo, "plataforma.administrar")


def test_restritiva_prevalece_sobre_adicional_da_mesma_operacao():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "prevalencia.sintetico@example.com",
        "usuario-prevalencia",
        perfil="Recepcionista",
    )
    permissao = Permissao.objects.get(codigo="financeiro.receber")
    adicional = PermissaoIndividual.objects.create(
        vinculo=vinculo,
        permissao=permissao,
        tipo=PermissaoIndividual.Tipo.ADICIONAL,
    )
    assert usuario_pode(vinculo, "financeiro.receber")

    adicional.tipo = PermissaoIndividual.Tipo.RESTRITIVA
    adicional.save()
    assert not usuario_pode(vinculo, "financeiro.receber")


def test_resolucao_prefere_personalizado_da_organizacao():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    personalizado = Perfil.objects.create(
        nome="Médico",
        tipo=Perfil.Tipo.PERSONALIZADO,
        organizacao=organizacao,
    )
    vinculo = criar_vinculo(
        organizacao,
        "precedencia.sintetico@example.com",
        "usuario-precedencia",
        perfil="Médico",
    )
    assert resolver_perfil(vinculo) == personalizado


def test_vinculo_inativo_nao_pode_operar():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "inativo.sintetico@example.com",
        "usuario-inativo",
        perfil="Médico",
    )
    vinculo.estado = VinculoOrganizacao.Estado.INATIVO
    vinculo.save(update_fields=["estado", "atualizado_em"])
    assert not usuario_pode(vinculo, "prontuario.visualizar")


# --- Testes de borda adicionados pelo QA ---


def test_seed_idempotente_nao_duplica_vinculos_de_perfil_e_permissao():
    carregar_dados_iniciais()
    total_vinculos = PerfilPermissao.objects.count()
    assert total_vinculos > 0

    carregar_dados_iniciais()

    assert PerfilPermissao.objects.count() == total_vinculos


def test_prontuario_ausente_de_todos_os_perfis_predefinidos_nao_clinicos():
    carregar_dados_iniciais()
    for nome in [
        "Proprietário",
        "Administrador",
        "Recepcionista",
        "Financeiro",
        "Administrador SaaS",
    ]:
        perfil = Perfil.objects.get(nome=nome, organizacao__isnull=True)
        assert not any(
            codigo.startswith("prontuario.") for codigo in perfil.codigos_permissoes()
        ), nome


def test_perfil_personalizado_de_outra_organizacao_nao_influencia_resolucao():
    carregar_dados_iniciais()
    organizacao_a = criar_organizacao("Clínica Sintética A")
    organizacao_b = criar_organizacao("Clínica Sintética B", documento="12345678000195")
    personalizado_da_org_a = Perfil.objects.create(
        nome="Médico",
        tipo=Perfil.Tipo.PERSONALIZADO,
        organizacao=organizacao_a,
    )
    vinculo_da_org_b = criar_vinculo(
        organizacao_b,
        "isolamento.perfil@example.com",
        "usuario-isolamento-perfil",
        perfil="Médico",
    )

    resolvido = resolver_perfil(vinculo_da_org_b)

    assert resolvido != personalizado_da_org_a
    assert resolvido is not None
    assert resolvido.tipo == Perfil.Tipo.PREDEFINIDO
    assert resolvido.organizacao is None


def test_content_types_dos_models_do_projeto_existem_apos_migrate():
    # Os apps do projeto concentram models em `modelos*.py`; os módulos
    # `models.py` de cada app reexportam esses models para que o
    # post_migrate de `contenttypes` crie os registros na migração.
    # Esta consulta vai direto ao banco (sem get_for_model, que criaria
    # o registro sob demanda e mascararia o defeito).
    for app_label, model in [
        ("usuarios", "usuario"),
        ("usuarios", "perfil"),
        ("usuarios", "permissao"),
        ("usuarios", "permissaoindividual"),
        ("usuarios", "vinculoorganizacao"),
        ("organizacoes", "organizacao"),
        ("organizacoes", "unidade"),
        ("organizacoes", "plano"),
        ("organizacoes", "assinatura"),
        ("organizacoes", "registrouso"),
    ]:
        assert ContentType.objects.filter(app_label=app_label, model=model).exists(), (
            f"{app_label}.{model}"
        )
