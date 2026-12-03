"""Testes do motor de autorização e dos cenários de enforcement."""

import pytest
from django.contrib.admin.models import ADDITION, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import connection
from django.test.utils import CaptureQueriesContext
from pytest_bdd import given, scenario, then, when
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework.views import APIView

from apps.comum.tenant import usar_organizacao
from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.autorizacao import PermissaoModulo, permissao_modulo, usuario_pode
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_permissoes import (
    Perfil,
    PerfilPermissao,
    Permissao,
    PermissaoIndividual,
)
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

CNPJ_SINTETICO_1 = "11222333000181"
CNPJ_SINTETICO_2 = "12345678000195"


def criar_organizacao(
    nome: str = "Clínica Sintética",
    documento: str = CNPJ_SINTETICO_1,
) -> Organizacao:
    return Organizacao.objects.create(documento=documento, nome=nome)


def criar_usuario(email: str, username: str) -> Usuario:
    return Usuario.objects.create_user(
        username=username,
        email=email,
        password="senha-sintetica-123",
    )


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


class VisaoEdicaoFinanceira(APIView):
    permission_classes = [PermissaoModulo("financeiro", "editar")]

    def post(self, request):
        return Response({"resultado": "executado"})


class VisaoProntuario(APIView):
    permission_classes = [permissao_modulo("prontuario", "visualizar")]

    def get(self, request):
        return Response({"resultado": "executado"})


def executar_requisicao(
    view,
    usuario: Usuario,
    organizacao: Organizacao | None,
    metodo: str = "post",
):
    fabrica = APIRequestFactory()
    cabecalhos = {}
    if organizacao is not None:
        cabecalhos["HTTP_X_ORGANIZACAO_ID"] = str(organizacao.pk)
    requisicao = fabrica.generic(metodo, "/protegido/", **cabecalhos)
    force_authenticate(requisicao, user=usuario)
    return view.as_view()(requisicao)


# --- BDD: backend nega edição sem permissão ---


@scenario("features/perfis_e_permissoes.feature", "Permissão é verificada no backend")
def test_bdd_permissao_verificada_no_backend():
    pass


@given(
    "que um usuário sem permissão de editar no módulo financeiro",
    target_fixture="contexto",
)
def usuario_sem_editar_financeiro():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "sem-edicao.sintetico@example.com",
        "usuario-sem-edicao",
        "Recepcionista",
    )
    return {"organizacao": organizacao, "vinculo": vinculo}


@when("ele tenta executar a operação de edição no financeiro")
def tentar_editar_financeiro(contexto):
    contexto["resposta"] = executar_requisicao(
        VisaoEdicaoFinanceira,
        contexto["vinculo"].usuario,
        contexto["organizacao"],
    )


@then("o backend nega a operação com erro de permissão")
def backend_nega_edicao(contexto):
    assert contexto["resposta"].status_code == status.HTTP_403_FORBIDDEN


# --- BDD: adicional amplia somente uma operação ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Permissões individuais adicionais ampliam o perfil",
)
def test_bdd_adicional_amplia_perfil():
    pass


@given("que um recepcionista sem acesso a recebimentos", target_fixture="contexto")
def recepcionista_sem_recebimento():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "recepcao.limitada@example.com",
        "usuario-recepcao-limitada",
        "Recepcionista",
    )
    assert not usuario_pode(vinculo.usuario, organizacao, "financeiro", "receber")
    return {"organizacao": organizacao, "vinculo": vinculo}


@when("o administrador concede a permissão individual de receber pagamentos")
def conceder_recebimento_individual(contexto):
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="financeiro.receber"),
        tipo=PermissaoIndividual.Tipo.ADICIONAL,
    )


@then("o usuário passa a poder executar apenas essa operação financeira")
def apenas_recebimento_liberado(contexto):
    assert usuario_pode(
        contexto["vinculo"].usuario,
        contexto["organizacao"],
        "financeiro",
        "receber",
    )


@then("continua sem acesso integral ao financeiro")
def financeiro_integral_continua_negado(contexto):
    for operacao in ["visualizar", "editar", "estornar", "fechar_caixa"]:
        assert not usuario_pode(
            contexto["vinculo"].usuario,
            contexto["organizacao"],
            "financeiro",
            operacao,
        ), operacao


# --- BDD: restritiva limita o perfil ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Permissões individuais restritivas limitam o perfil",
)
def test_bdd_restritiva_limita_perfil():
    pass


@given(
    "que um usuário com perfil que permite cancelar atendimentos",
    target_fixture="contexto",
)
def usuario_com_cancelar_atendimentos():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "cancelamento.sintetico@example.com",
        "usuario-cancelamento",
        "Recepcionista",
    )
    assert usuario_pode(vinculo.usuario, organizacao, "recepcao", "cancelar")
    return {"organizacao": organizacao, "vinculo": vinculo}


@when("o administrador aplica restrição individual nessa operação")
def aplicar_restricao_cancelamento(contexto):
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="recepcao.cancelar"),
        tipo=PermissaoIndividual.Tipo.RESTRITIVA,
    )


@then("o usuário perde a capacidade de cancelar atendimentos")
def cancelamento_perdido(contexto):
    assert not usuario_pode(
        contexto["vinculo"].usuario,
        contexto["organizacao"],
        "recepcao",
        "cancelar",
    )


@then("as demais permissões do perfil permanecem")
def demais_permissoes_do_perfil_permanecem(contexto):
    for operacao in ["visualizar", "cadastrar", "editar"]:
        assert usuario_pode(
            contexto["vinculo"].usuario,
            contexto["organizacao"],
            "recepcao",
            operacao,
        ), operacao


# --- BDD: prontuário exige permissão clínica ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Acesso ao prontuário exige permissão clínica específica",
)
def test_bdd_prontuario_exige_permissao_clinica():
    pass


@given("que um usuário sem permissão clínica de prontuário", target_fixture="contexto")
def usuario_sem_permissao_prontuario():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "sem-prontuario.sintetico@example.com",
        "usuario-sem-prontuario",
        "Financeiro",
    )
    return {"organizacao": organizacao, "vinculo": vinculo}


@when("ele tenta acessar o prontuário de um paciente")
def tentar_acessar_prontuario(contexto):
    contexto["resposta"] = executar_requisicao(
        VisaoProntuario,
        contexto["vinculo"].usuario,
        contexto["organizacao"],
        metodo="get",
    )


@then("o backend nega o acesso")
def backend_nega_prontuario(contexto):
    assert contexto["resposta"].status_code == status.HTTP_403_FORBIDDEN


# --- BDD: restrição obrigatória não contornável ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Perfil personalizado não contorna restrições obrigatórias",
)
def test_bdd_perfil_personalizado_nao_contorna_restricao():
    pass


@given(
    "que existe uma restrição obrigatória de segurança na plataforma",
    target_fixture="contexto",
)
def restricao_obrigatoria_da_plataforma():
    carregar_dados_iniciais()
    return {
        "organizacao": criar_organizacao(),
        "permissao": Permissao.objects.get(codigo="plataforma.administrar"),
    }


@when("um administrador tenta criar perfil personalizado que a viole")
def tentar_violacao_de_restricao_obrigatoria(contexto):
    perfil = Perfil.objects.create(
        nome="Perfil sem Fronteira",
        tipo=Perfil.Tipo.PERSONALIZADO,
        organizacao=contexto["organizacao"],
    )
    contexto["perfil"] = perfil
    try:
        PerfilPermissao.objects.create(perfil=perfil, permissao=contexto["permissao"])
        contexto["erro"] = None
    except ValidationError as erro:
        contexto["erro"] = erro


@then("a operação é rejeitada ou a restrição prevalece no uso")
def restricao_obrigatoria_prevalece(contexto):
    assert contexto["erro"] is not None
    vinculo = criar_vinculo(
        contexto["organizacao"],
        "sem-fronteira.sintetico@example.com",
        "usuario-sem-fronteira",
        "Perfil sem Fronteira",
    )
    assert not usuario_pode(
        vinculo.usuario,
        contexto["organizacao"],
        "plataforma",
        "administrar",
    )


# --- BDD: alteração de permissões preserva histórico ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Alteração de permissões não altera histórico de operações",
)
def test_bdd_alteracao_permissoes_preserva_historico():
    pass


@given(
    "que um usuário executou operações registradas com determinado perfil",
    target_fixture="contexto",
)
def usuario_com_historico_operacional():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "historico.permissoes@example.com",
        "usuario-historico-permissoes",
        "Recepcionista",
    )
    registro = LogEntry.objects.create(
        user=vinculo.usuario,
        content_type_id=ContentType.objects.get_for_model(Organizacao).pk,
        object_id=organizacao.pk,
        object_repr=organizacao.nome,
        action_flag=ADDITION,
        change_message="Operação sintética registrada em teste.",
    )
    return {"organizacao": organizacao, "vinculo": vinculo, "registro": registro}


@when("suas permissões são alteradas")
def alterar_permissoes_individuais(contexto):
    PermissaoIndividual.objects.create(
        vinculo=contexto["vinculo"],
        permissao=Permissao.objects.get(codigo="financeiro.receber"),
        tipo=PermissaoIndividual.Tipo.ADICIONAL,
    )


@then("os registros históricos das operações anteriores permanecem inalterados")
def registros_historicos_permanecem(contexto):
    registro = LogEntry.objects.get(pk=contexto["registro"].pk)
    assert registro.user == contexto["vinculo"].usuario
    assert registro.action_flag == ADDITION
    assert registro.change_message == "Operação sintética registrada em teste."


# --- BDD: profissão não determina permissão ---


@scenario(
    "features/perfis_e_permissoes.feature",
    "Profissão não determina permissões automaticamente",
)
def test_bdd_profissao_nao_determina_permissao():
    pass


@given("que dois profissionais da mesma categoria na organização", target_fixture="contexto")
def dois_profissionais_da_mesma_categoria():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    return {
        "organizacao": organizacao,
        "vinculo_clinico": criar_vinculo(
            organizacao,
            "categoria.clinico@example.com",
            "usuario-categoria-clinico",
            "Médico",
        ),
        "vinculo_recepcao": criar_vinculo(
            organizacao,
            "categoria.recepcao@example.com",
            "usuario-categoria-recepcao",
            "Recepcionista",
        ),
    }


@when("recebem perfis de acesso diferentes")
def receber_perfis_de_acesso_diferentes(contexto):
    assert contexto["vinculo_clinico"].perfil != contexto["vinculo_recepcao"].perfil


@then("possuem permissões diferentes apesar da mesma categoria profissional")
def permissoes_diferentes_para_mesma_categoria(contexto):
    organizacao = contexto["organizacao"]
    assert usuario_pode(
        contexto["vinculo_clinico"].usuario,
        organizacao,
        "prontuario",
        "visualizar",
    )
    assert not usuario_pode(
        contexto["vinculo_recepcao"].usuario,
        organizacao,
        "prontuario",
        "visualizar",
    )


# --- Testes unitários e de integração DRF ---


def test_sem_vinculo_na_organizacao_nega_mesmo_admin_saas_de_outra():
    carregar_dados_iniciais()
    organizacao_alvo = criar_organizacao("Clínica Alvo", CNPJ_SINTETICO_1)
    outra_organizacao = criar_organizacao("Clínica Origem", CNPJ_SINTETICO_2)
    usuario = criar_usuario("saas.sintetico@example.com", "usuario-saas")
    VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=outra_organizacao,
        perfil="Administrador SaaS",
    )

    assert not usuario_pode(usuario, organizacao_alvo, "plataforma", "administrar")
    assert usuario_pode(usuario, outra_organizacao, "plataforma", "administrar")


def test_vinculos_inativo_e_removido_negam_tudo():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    for indice, estado in enumerate(
        [VinculoOrganizacao.Estado.INATIVO, VinculoOrganizacao.Estado.REMOVIDO],
        start=1,
    ):
        vinculo = criar_vinculo(
            organizacao,
            f"estado{indice}.sintetico@example.com",
            f"usuario-estado-{indice}",
            "Médico",
        )
        vinculo.estado = estado
        vinculo.save(update_fields=["estado", "atualizado_em"])
        assert not usuario_pode(vinculo.usuario, organizacao, "prontuario", "visualizar")


def test_unidade_exige_mesma_organizacao_e_vinculo_ativo():
    carregar_dados_iniciais()
    organizacao = criar_organizacao("Clínica Unidade", CNPJ_SINTETICO_1)
    outra = criar_organizacao("Outra Clínica", CNPJ_SINTETICO_2)
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade Sintética")
    unidade_alheia = Unidade.objects.create(organizacao=outra, nome="Unidade Alheia")
    vinculo = criar_vinculo(
        organizacao,
        "unidade.autorizacao@example.com",
        "usuario-unidade-autorizacao",
        "Médico",
    )

    assert not usuario_pode(
        vinculo.usuario,
        organizacao,
        "prontuario",
        "visualizar",
        unidade=unidade,
    )
    assert not usuario_pode(
        vinculo.usuario,
        organizacao,
        "prontuario",
        "visualizar",
        unidade=unidade_alheia,
    )

    vinculo_unidade = VinculoUnidade.objects.create(
        vinculo_organizacional=vinculo,
        unidade=unidade,
    )
    assert usuario_pode(
        vinculo.usuario,
        organizacao,
        "prontuario",
        "visualizar",
        unidade=unidade,
    )

    vinculo_unidade.estado = VinculoUnidade.Estado.INATIVO
    vinculo_unidade.save(update_fields=["estado", "atualizado_em"])
    assert not usuario_pode(
        vinculo.usuario,
        organizacao,
        "prontuario",
        "visualizar",
        unidade=unidade,
    )


def test_prontuario_negado_sem_clinica_e_permitido_com_permissao_clinica():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    financeiro = criar_vinculo(
        organizacao,
        "financeiro.clinico@example.com",
        "usuario-financeiro-clinico",
        "Financeiro",
    )
    medico = criar_vinculo(
        organizacao,
        "medico.clinico@example.com",
        "usuario-medico-clinico",
        "Médico",
    )

    resposta_negada = executar_requisicao(
        VisaoProntuario,
        financeiro.usuario,
        organizacao,
        metodo="get",
    )
    resposta_permitida = executar_requisicao(
        VisaoProntuario,
        medico.usuario,
        organizacao,
        metodo="get",
    )

    assert resposta_negada.status_code == status.HTTP_403_FORBIDDEN
    assert resposta_permitida.status_code == status.HTTP_200_OK


def test_permissao_drf_permite_requisicao_bem_formada_com_perfil_adequado():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "financeiro.edicao@example.com",
        "usuario-financeiro-edicao",
        "Financeiro",
    )

    resposta = executar_requisicao(VisaoEdicaoFinanceira, vinculo.usuario, organizacao)

    assert resposta.status_code == status.HTTP_200_OK
    assert resposta.data == {"resultado": "executado"}


def test_fallback_usa_vinculo_unico_e_multiplos_vinculos_exigem_contexto():
    carregar_dados_iniciais()
    organizacao_a = criar_organizacao("Clínica A", CNPJ_SINTETICO_1)
    organizacao_b = criar_organizacao("Clínica B", CNPJ_SINTETICO_2)
    unico = criar_vinculo(
        organizacao_a,
        "vinculo.unico@example.com",
        "usuario-vinculo-unico",
        "Financeiro",
    )
    resposta_unico = executar_requisicao(VisaoEdicaoFinanceira, unico.usuario, None)
    assert resposta_unico.status_code == status.HTTP_200_OK

    usuario_multiplo = criar_usuario("multiplo.sintetico@example.com", "usuario-multiplo")
    for organizacao in [organizacao_a, organizacao_b]:
        VinculoOrganizacao.objects.create(
            usuario=usuario_multiplo,
            organizacao=organizacao,
            perfil="Financeiro",
        )
    resposta_ambigua = executar_requisicao(VisaoEdicaoFinanceira, usuario_multiplo, None)
    resposta_explicita = executar_requisicao(
        VisaoEdicaoFinanceira,
        usuario_multiplo,
        organizacao_b,
    )

    assert resposta_ambigua.status_code == status.HTTP_403_FORBIDDEN
    assert resposta_explicita.status_code == status.HTTP_200_OK


def test_contexto_de_tenant_tem_precedencia_sobre_cabecalho():
    carregar_dados_iniciais()
    organizacao_contexto = criar_organizacao("Clínica Contexto", CNPJ_SINTETICO_1)
    organizacao_cabecalho = criar_organizacao("Clínica Cabeçalho", CNPJ_SINTETICO_2)
    vinculo = criar_vinculo(
        organizacao_contexto,
        "contexto.tenant@example.com",
        "usuario-contexto-tenant",
        "Financeiro",
    )

    with usar_organizacao(organizacao_contexto):
        resposta = executar_requisicao(
            VisaoEdicaoFinanceira,
            vinculo.usuario,
            organizacao_cabecalho,
        )

    assert resposta.status_code == status.HTTP_200_OK


def test_cache_da_requisicao_evita_consultas_repetidas():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "cache.autorizacao@example.com",
        "usuario-cache-autorizacao",
        "Financeiro",
    )
    fabrica = APIRequestFactory()
    requisicao = fabrica.post(
        "/protegido/",
        HTTP_X_ORGANIZACAO_ID=str(organizacao.pk),
    )
    force_authenticate(requisicao, user=vinculo.usuario)
    requisicao.user = vinculo.usuario
    permissao = PermissaoModulo("financeiro", "editar")
    view = VisaoEdicaoFinanceira()

    assert permissao.has_permission(requisicao, view) is True
    with CaptureQueriesContext(connection) as consultas:
        assert permissao.has_permission(requisicao, view) is True
    assert len(consultas) == 0


def test_cabecalho_de_unidade_invalida_nega_mesmo_com_permissao_do_perfil():
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "unidade.invalida@example.com",
        "usuario-unidade-invalida",
        "Médico",
    )
    fabrica = APIRequestFactory()
    requisicao = fabrica.get(
        "/protegido/",
        HTTP_X_ORGANIZACAO_ID=str(organizacao.pk),
        HTTP_X_UNIDADE_ID="999999",
    )
    force_authenticate(requisicao, user=vinculo.usuario)
    requisicao.user = vinculo.usuario

    assert (
        PermissaoModulo("prontuario", "visualizar").has_permission(
            requisicao,
            VisaoProntuario(),
        )
        is False
    )


def test_resolucao_direta_usa_poucas_consultas(django_assert_num_queries):
    carregar_dados_iniciais()
    organizacao = criar_organizacao()
    vinculo = criar_vinculo(
        organizacao,
        "consultas.autorizacao@example.com",
        "usuario-consultas-autorizacao",
        "Médico",
    )

    with django_assert_num_queries(5):
        assert usuario_pode(vinculo.usuario, organizacao, "prontuario", "visualizar")
