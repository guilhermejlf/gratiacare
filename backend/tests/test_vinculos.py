"""Testes e step definitions de vínculos organizacionais e de unidades."""

import pytest
from django.contrib.admin.models import ADDITION, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from pytest_bdd import given, scenario, then, when

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade

pytestmark = pytest.mark.django_db

CNPJ_SINTETICO_1 = "11222333000181"
CNPJ_SINTETICO_2 = "12345678000195"


def criar_organizacao(documento: str, nome: str) -> Organizacao:
    return Organizacao.objects.create(documento=documento, nome=nome)


def criar_usuario(email: str, username: str) -> Usuario:
    return Usuario.objects.create_user(
        username=username,
        email=email,
        password="senha-sintetica-123",
    )


def criar_usuario_com_dois_vinculos() -> dict:
    organizacao_1 = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética Um")
    organizacao_2 = criar_organizacao(CNPJ_SINTETICO_2, "Clínica Sintética Dois")
    usuario = criar_usuario("vinculos.sintetico@example.com", "usuario-vinculos")
    vinculo_1 = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao_1,
        perfil="gestor",
        configuracoes={"permissoes": ["agenda:editar"]},
    )
    vinculo_2 = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao_2,
        perfil="profissional",
        configuracoes={"permissoes": ["pacientes:ler"]},
    )
    return {
        "usuario": usuario,
        "organizacao_1": organizacao_1,
        "organizacao_2": organizacao_2,
        "vinculo_1": vinculo_1,
        "vinculo_2": vinculo_2,
    }


# --- BDD: cadastro de usuário com vínculo ---


@scenario(
    "features/usuarios_e_vinculos.feature",
    "Usuário autorizado cadastra novo usuário na organização",
)
def test_bdd_cadastro_com_vinculo():
    pass


@given("que existe uma organização ativa com um usuário autorizado", target_fixture="contexto")
def organizacao_com_usuario_autorizado():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    autorizado = criar_usuario("autorizado.sintetico@example.com", "usuario-autorizado")
    VinculoOrganizacao.objects.create(
        usuario=autorizado,
        organizacao=organizacao,
        perfil="administrador",
        configuracoes={"permissoes": ["usuarios:gerenciar"]},
    )
    return {"organizacao": organizacao, "autorizado": autorizado}


@when(
    "o usuário autorizado cadastra um novo usuário com vínculo na organização",
    target_fixture="novo_vinculo",
)
def cadastrar_usuario_com_vinculo(contexto):
    novo_usuario = criar_usuario("novo.sintetico@example.com", "usuario-novo")
    return VinculoOrganizacao.objects.create(
        usuario=novo_usuario,
        organizacao=contexto["organizacao"],
        perfil="recepcionista",
        configuracoes={"permissoes": ["agenda:ler"], "tema": "claro"},
    )


@then("o usuário é criado com vínculo ativo naquela organização")
def usuario_criado_com_vinculo_ativo(novo_vinculo, contexto):
    assert novo_vinculo.pk is not None
    assert novo_vinculo.estado == VinculoOrganizacao.Estado.ATIVO
    assert novo_vinculo.organizacao == contexto["organizacao"]
    assert novo_vinculo.criado_em is not None
    assert novo_vinculo.atualizado_em is not None


@then("o vínculo possui perfil e configurações próprios")
def vinculo_possui_perfil_e_configuracoes(novo_vinculo):
    assert novo_vinculo.perfil == "recepcionista"
    assert novo_vinculo.configuracoes == {"permissoes": ["agenda:ler"], "tema": "claro"}


# --- BDD: múltiplos vínculos independentes ---


@scenario("features/usuarios_e_vinculos.feature", "Usuário possui vínculos com várias organizações")
def test_bdd_multiplos_vinculos():
    pass


@given("que um usuário possui vínculos ativos em duas organizações", target_fixture="contexto")
def usuario_com_dois_vinculos_ativos():
    return criar_usuario_com_dois_vinculos()


@when("ele consulta suas organizações disponíveis")
def consultar_organizacoes_disponiveis(contexto):
    contexto["organizacoes_disponiveis"] = list(
        Organizacao.objects.filter(
            vinculos_usuarios__usuario=contexto["usuario"],
            vinculos_usuarios__estado=VinculoOrganizacao.Estado.ATIVO,
        ).order_by("id")
    )


@then("as duas organizações são listadas")
def duas_organizacoes_listadas(contexto):
    assert contexto["organizacoes_disponiveis"] == [
        contexto["organizacao_1"],
        contexto["organizacao_2"],
    ]


@then("cada vínculo mantém permissões independentes")
def vinculos_mantem_permissoes_independentes(contexto):
    assert contexto["vinculo_1"].perfil == "gestor"
    assert contexto["vinculo_2"].perfil == "profissional"
    assert contexto["vinculo_1"].configuracoes["permissoes"] == ["agenda:editar"]
    assert contexto["vinculo_2"].configuracoes["permissoes"] == ["pacientes:ler"]


# --- BDD: remoção lógica independente ---


@scenario(
    "features/usuarios_e_vinculos.feature", "Remoção de vínculo não afeta outras organizações"
)
def test_bdd_remocao_independente():
    pass


@given("que um usuário possui vínculos em duas organizações", target_fixture="contexto")
def usuario_com_dois_vinculos():
    return criar_usuario_com_dois_vinculos()


@when("o vínculo com a primeira organização é removido")
def remover_primeiro_vinculo(contexto):
    contexto["vinculo_1"].estado = VinculoOrganizacao.Estado.REMOVIDO
    contexto["vinculo_1"].save(update_fields=["estado", "atualizado_em"])


@then("o vínculo com a segunda organização permanece ativo")
def segundo_vinculo_permanece_ativo(contexto):
    contexto["vinculo_2"].refresh_from_db()
    assert contexto["vinculo_2"].estado == VinculoOrganizacao.Estado.ATIVO


@then("o usuário continua conseguindo acessar a segunda organização")
def usuario_acessa_segunda_organizacao(contexto):
    organizacoes_ativas = list(
        Organizacao.objects.filter(
            vinculos_usuarios__usuario=contexto["usuario"],
            vinculos_usuarios__estado=VinculoOrganizacao.Estado.ATIVO,
        )
    )
    assert contexto["organizacao_2"] in organizacoes_ativas
    assert contexto["organizacao_1"] not in organizacoes_ativas


# --- BDD: desativação preserva autoria e histórico ---


@scenario("features/usuarios_e_vinculos.feature", "Desativação de vínculo preserva histórico")
def test_bdd_desativacao_preserva_historico():
    pass


@given("que um usuário realizou operações registradas na organização", target_fixture="contexto")
def usuario_com_operacao_registrada():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("operador.sintetico@example.com", "usuario-operador")
    vinculo = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao,
        perfil="profissional",
    )
    registro = LogEntry.objects.create(
        user=usuario,
        content_type_id=ContentType.objects.get_for_model(organizacao).pk,
        object_id=organizacao.pk,
        object_repr=organizacao.nome,
        action_flag=ADDITION,
        change_message="Operação sintética registrada em teste.",
    )
    return {
        "organizacao": organizacao,
        "usuario": usuario,
        "vinculo": vinculo,
        "registro": registro,
    }


@when("seu vínculo é desativado")
def desativar_vinculo(contexto):
    contexto["criado_em_original"] = contexto["vinculo"].criado_em
    contexto["vinculo"].estado = VinculoOrganizacao.Estado.INATIVO
    contexto["vinculo"].save(update_fields=["estado", "atualizado_em"])


@then("o histórico de autoria das operações anteriores é preservado")
def historico_de_autoria_preservado(contexto):
    assert LogEntry.objects.filter(pk=contexto["registro"].pk, user=contexto["usuario"]).exists()
    vinculo = VinculoOrganizacao.objects.get(pk=contexto["vinculo"].pk)
    assert vinculo.criado_em == contexto["criado_em_original"]
    assert vinculo.estado == VinculoOrganizacao.Estado.INATIVO


@then("o usuário não consegue mais operar naquela organização")
def usuario_nao_opera_mais_na_organizacao(contexto):
    assert not VinculoOrganizacao.objects.filter(
        usuario=contexto["usuario"],
        organizacao=contexto["organizacao"],
        estado=VinculoOrganizacao.Estado.ATIVO,
    ).exists()


# --- Testes unitários ---


def test_criar_vinculo_com_configuracoes_proprias():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("configuracoes.sintetico@example.com", "usuario-configuracoes")
    configuracoes = {"permissoes": ["agenda:ler"], "notificacoes": {"email": True}}

    vinculo = VinculoOrganizacao.objects.create(
        usuario=usuario,
        organizacao=organizacao,
        perfil="recepcionista",
        configuracoes=configuracoes,
    )

    assert vinculo.perfil == "recepcionista"
    assert vinculo.configuracoes == configuracoes
    assert vinculo.criado_em is not None
    assert vinculo.atualizado_em is not None


def test_usuario_possui_vinculos_independentes_em_duas_organizacoes():
    contexto = criar_usuario_com_dois_vinculos()

    assert contexto["vinculo_1"].organizacao != contexto["vinculo_2"].organizacao
    assert contexto["vinculo_1"].perfil != contexto["vinculo_2"].perfil
    assert contexto["vinculo_1"].configuracoes != contexto["vinculo_2"].configuracoes


def test_unicidade_de_vinculo_por_usuario_e_organizacao():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("unico.sintetico@example.com", "usuario-unico")
    VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)

    with transaction.atomic(), pytest.raises(IntegrityError):
        VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)

    assert VinculoOrganizacao.objects.filter(usuario=usuario, organizacao=organizacao).count() == 1


def test_remocao_de_um_vinculo_nao_afeta_outra_organizacao():
    contexto = criar_usuario_com_dois_vinculos()
    contexto["vinculo_1"].estado = VinculoOrganizacao.Estado.REMOVIDO
    contexto["vinculo_1"].save()

    contexto["vinculo_2"].refresh_from_db()
    assert contexto["vinculo_1"].estado == VinculoOrganizacao.Estado.REMOVIDO
    assert contexto["vinculo_2"].estado == VinculoOrganizacao.Estado.ATIVO


def test_desativacao_preserva_vinculo_e_vinculos_de_unidade_sem_cascata():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade Sintética")
    usuario = criar_usuario("desativacao.sintetico@example.com", "usuario-desativacao")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    vinculo_unidade = VinculoUnidade.objects.create(
        vinculo_organizacional=vinculo,
        unidade=unidade,
    )
    criado_em = vinculo.criado_em

    vinculo.estado = VinculoOrganizacao.Estado.INATIVO
    vinculo.save(update_fields=["estado", "atualizado_em"])

    assert VinculoOrganizacao.objects.filter(pk=vinculo.pk).exists()
    assert VinculoUnidade.objects.filter(pk=vinculo_unidade.pk).exists()
    vinculo.refresh_from_db()
    assert vinculo.criado_em == criado_em
    assert vinculo.estado == VinculoOrganizacao.Estado.INATIVO


def test_vinculo_unidade_exige_unidade_da_mesma_organizacao():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética Um")
    outra_organizacao = criar_organizacao(CNPJ_SINTETICO_2, "Clínica Sintética Dois")
    unidade_alheia = Unidade.objects.create(organizacao=outra_organizacao, nome="Unidade Alheia")
    usuario = criar_usuario("unidade.sintetico@example.com", "usuario-unidade")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)

    with pytest.raises(ValidationError):
        VinculoUnidade.objects.create(
            vinculo_organizacional=vinculo,
            unidade=unidade_alheia,
        )

    assert VinculoUnidade.objects.count() == 0


def test_unicidade_de_vinculo_por_unidade():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade Sintética")
    usuario = criar_usuario("unidade.unica@example.com", "usuario-unidade-unica")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    VinculoUnidade.objects.create(vinculo_organizacional=vinculo, unidade=unidade)

    with transaction.atomic(), pytest.raises(IntegrityError):
        VinculoUnidade.objects.create(vinculo_organizacional=vinculo, unidade=unidade)

    assert (
        VinculoUnidade.objects.filter(
            vinculo_organizacional=vinculo,
            unidade=unidade,
        ).count()
        == 1
    )


def test_unicidade_permanece_quando_vinculo_esta_removido():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("removido.unico@example.com", "usuario-removido-unico")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    vinculo.estado = VinculoOrganizacao.Estado.REMOVIDO
    vinculo.save(update_fields=["estado", "atualizado_em"])

    with transaction.atomic(), pytest.raises(IntegrityError):
        VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)

    vinculos = VinculoOrganizacao.objects.filter(usuario=usuario, organizacao=organizacao)
    assert vinculos.count() == 1
    assert vinculos.get().estado == VinculoOrganizacao.Estado.REMOVIDO


def test_estados_inativo_e_removido_preservam_o_mesmo_registro():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    usuario = criar_usuario("estados.sintetico@example.com", "usuario-estados")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    pk_original = vinculo.pk

    vinculo.estado = VinculoOrganizacao.Estado.INATIVO
    vinculo.save(update_fields=["estado", "atualizado_em"])
    assert VinculoOrganizacao.objects.filter(pk=pk_original, estado="inativo").exists()
    assert not VinculoOrganizacao.objects.filter(pk=pk_original, estado="removido").exists()

    vinculo.estado = VinculoOrganizacao.Estado.REMOVIDO
    vinculo.save(update_fields=["estado", "atualizado_em"])
    assert VinculoOrganizacao.objects.filter(pk=pk_original, estado="removido").exists()
    assert VinculoOrganizacao.objects.filter(usuario=usuario, organizacao=organizacao).count() == 1


def test_fks_protegem_contra_exclusao_em_cascata_destrutiva():
    organizacao = criar_organizacao(CNPJ_SINTETICO_1, "Clínica Sintética")
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade Sintética")
    usuario = criar_usuario("protecao.sintetico@example.com", "usuario-protecao")
    vinculo = VinculoOrganizacao.objects.create(usuario=usuario, organizacao=organizacao)
    vinculo_unidade = VinculoUnidade.objects.create(
        vinculo_organizacional=vinculo,
        unidade=unidade,
    )

    with pytest.raises(ProtectedError):
        vinculo.delete()
    with pytest.raises(ProtectedError):
        unidade.delete()
    with pytest.raises(ProtectedError):
        organizacao.delete()
    with pytest.raises(ProtectedError):
        usuario.delete()

    assert VinculoOrganizacao.objects.filter(pk=vinculo.pk).exists()
    assert VinculoUnidade.objects.filter(pk=vinculo_unidade.pk).exists()
    assert Unidade.objects.filter(pk=unidade.pk).exists()
    assert Organizacao.objects.filter(pk=organizacao.pk).exists()
    assert Usuario.objects.filter(pk=usuario.pk).exists()
