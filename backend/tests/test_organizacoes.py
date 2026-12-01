"""Testes dos modelos e validadores do app organizacoes."""

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, models, transaction
from django.test.utils import isolate_apps

from apps.comum.modelos import ModeloTenant
from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao, Unidade
from apps.organizacoes.validadores import cnpj_valido, cpf_valido

pytestmark = pytest.mark.django_db

CPF_VALIDO = "52998224725"
CNPJ_VALIDO = "11222333000181"


@pytest.mark.parametrize(
    ("natureza", "mascara", "digitos"),
    [
        (Organizacao.NaturezaContratual.AUTONOMO, "529.982.247-25", CPF_VALIDO),
        (Organizacao.NaturezaContratual.JURIDICA, "11.222.333/0001-81", CNPJ_VALIDO),
    ],
)
@pytest.mark.parametrize("validar", [True, False])
def test_documento_normalizado_antes_de_validar_e_persistir(natureza, mascara, digitos, validar):
    organizacao = Organizacao(natureza=natureza, documento=mascara, nome="Organizacao Sintetica")
    if validar:
        organizacao.full_clean()
        assert organizacao.documento == digitos
    organizacao.save()
    organizacao.refresh_from_db()
    assert organizacao.documento == digitos
    with pytest.raises(IntegrityError), transaction.atomic():
        Organizacao.objects.create(natureza=natureza, documento=mascara, nome="Duplicada Sintetica")
    duplicada = Organizacao(natureza=natureza, documento=mascara, nome="Duplicada Sintetica")
    with pytest.raises(ValidationError):
        duplicada.full_clean()


@isolate_apps("apps.comum")
def test_tenant_resolve_alvo_futuro_no_registro_da_subclasse(monkeypatch):
    monkeypatch.setenv("TENANT_MODEL", "comum.OrganizacaoFutura")

    class RegistroFuturo(ModeloTenant):
        class Meta:
            app_label = "comum"

    campo = RegistroFuturo._meta.get_field("organizacao")
    assert campo.remote_field.model == "comum.OrganizacaoFutura"

    class OrganizacaoFutura(models.Model):
        class Meta:
            app_label = "comum"

    assert campo.remote_field.model is OrganizacaoFutura
    assert RegistroFuturo._meta.apps is OrganizacaoFutura._meta.apps


def test_cpf_valido_passa():
    assert cpf_valido(CPF_VALIDO) is True
    assert cpf_valido("529.982.247-25") is True


def test_cnpj_valido_passa():
    assert cnpj_valido(CNPJ_VALIDO) is True
    assert cnpj_valido("11.222.333/0001-81") is True


def test_cpf_invalido_falha():
    assert cpf_valido("52998224726") is False
    assert cpf_valido("11111111111") is False
    assert cpf_valido("123") is False


def test_cnpj_invalido_falha():
    assert cnpj_valido("11222333000182") is False
    assert cnpj_valido("11111111111111") is False
    assert cnpj_valido("123") is False


def test_organizacao_autonomo_aceita_cpf_valido():
    organizacao = Organizacao(
        natureza=Organizacao.NaturezaContratual.AUTONOMO,
        documento=CPF_VALIDO,
        nome="Profissional Sintetico",
    )

    organizacao.full_clean()
    organizacao.save()

    assert organizacao.pk is not None


def test_organizacao_juridica_aceita_cnpj_valido():
    organizacao = Organizacao(
        natureza=Organizacao.NaturezaContratual.JURIDICA,
        documento=CNPJ_VALIDO,
        nome="Clinica Sintetica",
    )

    organizacao.full_clean()
    organizacao.save()

    assert organizacao.pk is not None


def test_organizacao_autonomo_rejeita_cpf_invalido():
    organizacao = Organizacao(
        natureza=Organizacao.NaturezaContratual.AUTONOMO,
        documento="52998224726",
        nome="Profissional Sintetico",
    )

    with pytest.raises(ValidationError):
        organizacao.full_clean()


def test_organizacao_juridica_rejeita_cnpj_invalido():
    organizacao = Organizacao(
        natureza=Organizacao.NaturezaContratual.JURIDICA,
        documento="11222333000182",
        nome="Clinica Sintetica",
    )

    with pytest.raises(ValidationError):
        organizacao.full_clean()


def test_documento_duplicado_e_rejeitado():
    Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clinica Um")
    duplicada = Organizacao(documento=CNPJ_VALIDO, nome="Clinica Dois")

    with pytest.raises(ValidationError):
        duplicada.full_clean()


def test_documento_duplicado_nao_persiste():
    Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clinica Um")

    with pytest.raises(IntegrityError), transaction.atomic():
        Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clinica Dois")

    assert Organizacao.objects.filter(documento=CNPJ_VALIDO).count() == 1


def test_unidade_exige_organizacao():
    campo = Unidade._meta.get_field("organizacao")

    assert campo.null is False
    assert campo.blank is False


def test_unidade_nao_persiste_sem_organizacao():
    with pytest.raises(IntegrityError), transaction.atomic():
        Unidade.objects.create(nome="Unidade sem organizacao")


def test_unidade_persiste_vinculada_a_organizacao():
    organizacao = Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clinica")

    unidade = Unidade.objects.create(organizacao=organizacao, nome="Matriz")

    assert unidade.pk is not None
    assert unidade.organizacao == organizacao


def test_contato_organizacao_inicia_pendente_de_validacao():
    organizacao = Organizacao.objects.create(documento=CNPJ_VALIDO, nome="Clinica")

    contato = ContatoOrganizacao.objects.create(
        organizacao=organizacao,
        nome="Responsavel Sintetico",
        email="responsavel.sintetico@example.com",
    )

    assert contato.estado == ContatoOrganizacao.Estado.PENDENTE_VALIDACAO


@pytest.mark.parametrize("documento", ["111.111.111-11", "000.000.000-00"])
def test_qa_cpf_repetido_com_pontuacao_e_rejeitado(documento):
    assert cpf_valido(documento) is False


@pytest.mark.parametrize(
    ("validador", "documento"),
    [
        (cpf_valido, "abc52998224725"),
        (cpf_valido, "529/982/247/25"),
        (cnpj_valido, "abc11222333000181"),
        (cnpj_valido, "11-222-333-0001-81"),
    ],
)
def test_qa_formato_incorreto_e_rejeitado(validador, documento):
    assert validador(documento) is False


@pytest.mark.parametrize(
    ("natureza", "documento"),
    [
        (Organizacao.NaturezaContratual.AUTONOMO, CNPJ_VALIDO),
        (Organizacao.NaturezaContratual.JURIDICA, CPF_VALIDO),
    ],
)
def test_qa_natureza_incompativel_com_documento(natureza, documento):
    organizacao = Organizacao(natureza=natureza, documento=documento, nome="Organizacao Sintetica")
    with pytest.raises(ValidationError) as erro:
        organizacao.full_clean()
    assert "documento" in erro.value.message_dict


def test_qa_cnpj_pontuado_preserva_validacao_dos_digitos():
    assert cnpj_valido("11.222.333/0001-81") is True
    assert cnpj_valido("11.222.333/0001-82") is False


def test_qa_update_normaliza_documento_antes_de_persistir():
    organizacao = Organizacao.objects.create(
        natureza=Organizacao.NaturezaContratual.AUTONOMO,
        documento=CPF_VALIDO,
        nome="Profissional Sintetico",
    )
    organizacao.documento = "529.982.247-25"

    organizacao.save()
    organizacao.refresh_from_db()

    assert organizacao.documento == CPF_VALIDO


def test_qa_documento_unico_cnpj_independe_da_pontuacao():
    Organizacao.objects.create(
        natureza=Organizacao.NaturezaContratual.JURIDICA,
        documento=CNPJ_VALIDO,
        nome="Clinica Sintetica Um",
    )
    duplicada = Organizacao(
        natureza=Organizacao.NaturezaContratual.JURIDICA,
        documento="11.222.333/0001-81",
        nome="Clinica Sintetica Dois",
    )
    with pytest.raises(ValidationError) as erro:
        duplicada.full_clean()
    assert "documento" in erro.value.message_dict


def test_qa_documento_unico_independe_da_pontuacao():
    Organizacao.objects.create(
        natureza=Organizacao.NaturezaContratual.AUTONOMO,
        documento=CPF_VALIDO,
        nome="Profissional Sintetico Um",
    )
    duplicada = Organizacao(
        natureza=Organizacao.NaturezaContratual.AUTONOMO,
        documento="529.982.247-25",
        nome="Profissional Sintetico Dois",
    )
    with pytest.raises(ValidationError) as erro:
        duplicada.full_clean()
    assert "documento" in erro.value.message_dict
