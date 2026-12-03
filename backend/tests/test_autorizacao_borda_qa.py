"""Testes de borda adicionados pelo QA da T-03-03 (sem commit).

Cobrem: isolamento entre organizações com perfil comum, combinação
perfil+adicional+restritiva na mesma resolução, unidade correta/errada da
mesma organização e ausência de vazamento de cache entre requisições e
entre usuários (risco de segurança).
"""

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework.views import APIView

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.autorizacao import PermissaoModulo, usuario_pode
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_permissoes import Permissao, PermissaoIndividual
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade
from apps.usuarios.seeds_perfis import carregar_dados_iniciais

pytestmark = pytest.mark.django_db

CNPJ_A = "11222333000181"
CNPJ_B = "12345678000195"


def criar_organizacao(nome: str, documento: str) -> Organizacao:
    return Organizacao.objects.create(documento=documento, nome=nome)


def criar_usuario(email: str, username: str) -> Usuario:
    return Usuario.objects.create_user(
        username=username,
        email=email,
        password="senha-sintetica-123",
    )


def criar_vinculo(organizacao, email, username, perfil):
    usuario = criar_usuario(email, username)
    return VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao,
        perfil=perfil,
    )


class VisaoProntuarioBorda(APIView):
    permission_classes = [PermissaoModulo("prontuario", "visualizar")]

    def get(self, request):
        return Response({"resultado": "executado"})


def executar_get(view, usuario, organizacao):
    fabrica = APIRequestFactory()
    requisicao = fabrica.get(
        "/protegido/",
        HTTP_X_ORGANIZACAO_ID=str(organizacao.pk),
    )
    force_authenticate(requisicao, user=usuario)
    return view.as_view()(requisicao)


def test_vinculo_em_org_a_nao_autoriza_org_b_com_perfil_comum():
    carregar_dados_iniciais()
    organizacao_a = criar_organizacao("Clínica QA A", CNPJ_A)
    organizacao_b = criar_organizacao("Clínica QA B", CNPJ_B)
    vinculo = criar_vinculo(
        organizacao_a,
        "borda.tenant@example.com",
        "usuario-borda-tenant",
        "Médico",
    )

    assert usuario_pode(vinculo.usuario, organizacao_a, "prontuario", "visualizar")
    assert not usuario_pode(vinculo.usuario, organizacao_b, "prontuario", "visualizar")

    resposta = executar_get(VisaoProntuarioBorda, vinculo.usuario, organizacao_b)
    assert resposta.status_code == status.HTTP_403_FORBIDDEN


def test_combinacao_perfil_adicional_restritiva_na_mesma_resolucao():
    carregar_dados_iniciais()
    organizacao = criar_organizacao("Clínica QA Combinação", CNPJ_A)
    vinculo = criar_vinculo(
        organizacao,
        "borda.combinacao@example.com",
        "usuario-borda-combinacao",
        "Recepcionista",
    )
    # perfil permite recepcao.cancelar; adicional amplia financeiro.receber
    assert usuario_pode(vinculo.usuario, organizacao, "recepcao", "cancelar")
    PermissaoIndividual.objects.create(
        vinculo=vinculo,
        permissao=Permissao.objects.get(codigo="financeiro.receber"),
        tipo=PermissaoIndividual.Tipo.ADICIONAL,
    )
    PermissaoIndividual.objects.create(
        vinculo=vinculo,
        permissao=Permissao.objects.get(codigo="recepcao.cancelar"),
        tipo=PermissaoIndividual.Tipo.RESTRITIVA,
    )

    # restritiva vence o perfil
    assert not usuario_pode(vinculo.usuario, organizacao, "recepcao", "cancelar")
    # adicional amplia somente a operação concedida
    assert usuario_pode(vinculo.usuario, organizacao, "financeiro", "receber")
    # demais operações financeiras continuam negadas
    for operacao in ["visualizar", "cadastrar", "editar", "cancelar", "estornar", "exportar"]:
        assert not usuario_pode(vinculo.usuario, organizacao, "financeiro", operacao), operacao
    # demais operações do perfil permanecem
    assert usuario_pode(vinculo.usuario, organizacao, "recepcao", "visualizar")


def test_unidade_correta_permite_e_unidade_errada_da_mesma_org_nega():
    carregar_dados_iniciais()
    organizacao = criar_organizacao("Clínica QA Unidades", CNPJ_A)
    unidade_autorizada = Unidade.objects.create(organizacao=organizacao, nome="Unidade X QA")
    unidade_nao_autorizada = Unidade.objects.create(organizacao=organizacao, nome="Unidade Y QA")
    vinculo = criar_vinculo(
        organizacao,
        "borda.unidade@example.com",
        "usuario-borda-unidade",
        "Médico",
    )
    VinculoUnidade.objects.create(
        vinculo_organizacional=vinculo,
        unidade=unidade_autorizada,
    )

    assert usuario_pode(
        vinculo.usuario,
        organizacao,
        "prontuario",
        "visualizar",
        unidade=unidade_autorizada,
    )
    assert not usuario_pode(
        vinculo.usuario,
        organizacao,
        "prontuario",
        "visualizar",
        unidade=unidade_nao_autorizada,
    )


def test_cache_nao_vaza_entre_usuarios_em_requisicoes_distintas():
    carregar_dados_iniciais()
    organizacao = criar_organizacao("Clínica QA Cache", CNPJ_A)
    medico = criar_vinculo(
        organizacao,
        "borda.cache.medico@example.com",
        "usuario-borda-cache-medico",
        "Médico",
    )
    financeiro = criar_vinculo(
        organizacao,
        "borda.cache.financeiro@example.com",
        "usuario-borda-cache-financeiro",
        "Financeiro",
    )

    # requisição do médico primeiro (popula qualquer cache indevido)...
    resposta_medico = executar_get(VisaoProntuarioBorda, medico.usuario, organizacao)
    # ...e a do financeiro depois: se o cache vazasse, seria 200
    resposta_financeiro = executar_get(VisaoProntuarioBorda, financeiro.usuario, organizacao)

    assert resposta_medico.status_code == status.HTTP_200_OK
    assert resposta_financeiro.status_code == status.HTTP_403_FORBIDDEN


def test_cache_nao_vaza_entre_requisições_apos_revogacao():
    carregar_dados_iniciais()
    organizacao = criar_organizacao("Clínica QA Revogação", CNPJ_A)
    vinculo = criar_vinculo(
        organizacao,
        "borda.cache.revogacao@example.com",
        "usuario-borda-cache-revogacao",
        "Médico",
    )

    resposta_antes = executar_get(VisaoProntuarioBorda, vinculo.usuario, organizacao)
    assert resposta_antes.status_code == status.HTTP_200_OK

    # restrição aplicada entre uma requisição e outra precisa valer já na próxima
    PermissaoIndividual.objects.create(
        vinculo=vinculo,
        permissao=Permissao.objects.get(codigo="prontuario.visualizar"),
        tipo=PermissaoIndividual.Tipo.RESTRITIVA,
    )
    resposta_depois = executar_get(VisaoProntuarioBorda, vinculo.usuario, organizacao)
    assert resposta_depois.status_code == status.HTTP_403_FORBIDDEN


def test_usuario_sem_nenhum_vinculo_nega():
    carregar_dados_iniciais()
    organizacao = criar_organizacao("Clínica QA Sem Vínculo", CNPJ_A)
    usuario = criar_usuario("borda.sem.vinculo@example.com", "usuario-borda-sem-vinculo")

    assert not usuario_pode(usuario, organizacao, "recepcao", "visualizar")
    resposta = executar_get(VisaoProntuarioBorda, usuario, organizacao)
    assert resposta.status_code == status.HTTP_403_FORBIDDEN
