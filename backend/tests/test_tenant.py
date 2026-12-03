"""Testes da base de isolamento de tenant (apps.comum)."""

import os
import threading
from importlib import import_module

import pytest
from django.db import IntegrityError, connection, models, transaction

from apps.comum.tenant import (
    definir_organizacao,
    limpar_organizacao,
    obter_organizacao,
    usar_organizacao,
)

os.environ.setdefault("TENANT_MODEL", "comum.OrganizacaoExemplo")
modelos = import_module("apps.comum.modelos")
ModeloTenant = modelos.ModeloTenant


class OrganizacaoExemplo(models.Model):
    """Organização sintética usada apenas nos testes."""

    nome = models.CharField(max_length=100)

    class Meta:
        app_label = "comum"


class RegistroTenantExemplo(ModeloTenant):
    """Model concreto mínimo derivado de ModeloTenant, só para testes."""

    descricao = models.CharField(max_length=100)

    class Meta:
        app_label = "comum"


pytestmark = pytest.mark.django_db


@pytest.fixture(scope="module", autouse=True)
def tabelas_dos_models_de_teste(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        # Com `models.py` no app `comum`, o migrate sincroniza os models sem
        # migração registrados no app (inclusive os de teste, importados na
        # coleta). A criação manual só é necessária quando a tabela ainda
        # não existe — a verificação também torna `--reuse-db` hermético.
        existentes = connection.introspection.table_names()
        with connection.schema_editor() as editor:
            if OrganizacaoExemplo._meta.db_table not in existentes:
                editor.create_model(OrganizacaoExemplo)
            if RegistroTenantExemplo._meta.db_table not in existentes:
                editor.create_model(RegistroTenantExemplo)


@pytest.fixture(autouse=True)
def limpar_contexto_apos_teste():
    yield
    limpar_organizacao()


def test_model_derivado_exige_organizacao():
    campo = RegistroTenantExemplo._meta.get_field("organizacao")

    assert campo.null is False
    assert campo.blank is False


def test_model_derivado_nao_persiste_sem_organizacao():
    with pytest.raises(IntegrityError), transaction.atomic():
        RegistroTenantExemplo.objects.create(descricao="registro sem organizacao")


def test_model_derivado_persiste_com_organizacao():
    organizacao = OrganizacaoExemplo.objects.create(nome="Org Sintetica")

    registro = RegistroTenantExemplo.objects.create(
        organizacao=organizacao, descricao="registro com organizacao"
    )

    assert registro.pk is not None
    assert RegistroTenantExemplo.objects.filter(organizacao=organizacao).count() == 1


def test_contexto_de_organizacao_com_bloco_with():
    organizacao = OrganizacaoExemplo.objects.create(nome="Org Sintetica")

    assert obter_organizacao() is None
    with usar_organizacao(organizacao):
        assert obter_organizacao() is organizacao
    assert obter_organizacao() is None


def test_definir_e_limpar_organizacao():
    organizacao = OrganizacaoExemplo.objects.create(nome="Org Sintetica")

    definir_organizacao(organizacao)
    assert obter_organizacao() is organizacao

    limpar_organizacao()
    assert obter_organizacao() is None


def test_usar_organizacao_aninhado_restaura_contexto_externo():
    org_a = OrganizacaoExemplo.objects.create(nome="Org A")
    org_b = OrganizacaoExemplo.objects.create(nome="Org B")

    with usar_organizacao(org_a):
        with usar_organizacao(org_b):
            assert obter_organizacao() is org_b
        assert obter_organizacao() is org_a
    assert obter_organizacao() is None


def test_contexto_de_organizacao_nao_vaza_para_outra_thread():
    organizacao = OrganizacaoExemplo.objects.create(nome="Org Sintetica")
    visto_em_outra_thread = []

    def verificar_contexto():
        visto_em_outra_thread.append(obter_organizacao())

    definir_organizacao(organizacao)
    thread = threading.Thread(target=verificar_contexto)
    thread.start()
    thread.join()

    assert visto_em_outra_thread == [None]
    assert obter_organizacao() is organizacao


def test_filtro_por_organizacao_isola_registros_entre_tenants():
    org_a = OrganizacaoExemplo.objects.create(nome="Org A")
    org_b = OrganizacaoExemplo.objects.create(nome="Org B")
    RegistroTenantExemplo.objects.create(organizacao=org_a, descricao="registro A")
    RegistroTenantExemplo.objects.create(organizacao=org_b, descricao="registro B")

    registros_a = RegistroTenantExemplo.objects.filter(organizacao=org_a)
    registros_b = RegistroTenantExemplo.objects.filter(organizacao=org_b)

    assert [r.descricao for r in registros_a] == ["registro A"]
    assert [r.descricao for r in registros_b] == ["registro B"]
    assert RegistroTenantExemplo.objects.count() == 2
