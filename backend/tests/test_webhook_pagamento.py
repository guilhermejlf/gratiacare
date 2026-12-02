"""Aceite do gateway simulado e preservação do ciclo comercial."""

from decimal import Decimal
from secrets import compare_digest

import pytest
from django.db.models.signals import pre_save
from pytest_bdd import given, scenarios, then, when
from rest_framework.test import APIClient

from apps.comum.integracoes.pagamento import PagamentoSimulado, obter_provedor_pagamento
from apps.organizacoes.modelos import Organizacao, Unidade
from apps.organizacoes.modelos_pagamento import Pagamento, WebhookRecebido
from apps.organizacoes.modelos_planos import Assinatura, Plano
from apps.organizacoes.servicos_assinatura import acesso_permitido, mudar_estado

pytestmark = pytest.mark.django_db
scenarios("features/pagamentos_e_assinatura.feature")


@given(
    "que existe uma organização com assinatura ativa e provedor de pagamento simulado configurado",
    target_fixture="contexto",
)
def preparar(monkeypatch, settings):
    monkeypatch.setenv("WEBHOOK_SECRET", "segredo-sintetico-testes")
    settings.PROVEDOR_PAGAMENTO = "apps.comum.integracoes.pagamento.PagamentoSimulado"
    organizacao = Organizacao.objects.create(nome="Clínica sintética", documento="11222333000181")
    unidade = Unidade.objects.create(organizacao=organizacao, nome="Unidade sintética")
    plano = Plano.objects.create(nome="Plano sintético", preco_base=Decimal("120"))
    assinatura = Assinatura.objects.create(organizacao=organizacao, plano=plano)
    provedor = obter_provedor_pagamento()
    assert isinstance(provedor, PagamentoSimulado)
    cobranca = provedor.cobrar(assinatura.pk, Decimal("120"))
    assert cobranca in provedor.cobrancas
    return {
        "assinatura": assinatura,
        "unidade": unidade,
        "cliente": APIClient(),
        "payload": {
            "id_externo": cobranca.id_externo,
            "tipo": "pagamento_confirmado",
            "assinatura_id": assinatura.pk,
            "organizacao_id": organizacao.pk,
            "valor": "120.00",
        },
    }


def enviar(contexto, token="segredo-sintetico-testes"):
    contexto["resposta"] = contexto["cliente"].post(
        "/api/webhooks/pagamento/", contexto["payload"], format="json", HTTP_X_WEBHOOK_TOKEN=token
    )


@when("o gateway envia uma notificação autenticada de pagamento confirmado")
def confirmar(contexto):
    enviar(contexto)
    assert contexto["resposta"].status_code == 200


@then("o evento é registrado no histórico de webhooks")
def evento_registrado(contexto):
    evento = WebhookRecebido.objects.get(id_externo=contexto["payload"]["id_externo"])
    assert evento.autenticado and evento.processado
    assert evento.payload == contexto["payload"]
    assert evento.resultado == "processado"


@then("o pagamento é registrado vinculado à assinatura")
def pagamento_registrado(contexto):
    pagamento = Pagamento.objects.get(assinatura=contexto["assinatura"])
    assert pagamento.valor == Decimal("120")
    assert pagamento.status == "confirmado"
    assert pagamento.organizacao_id == contexto["assinatura"].organizacao_id


@then("o estado da assinatura é atualizado conforme o evento")
def assinatura_confirmada(contexto):
    assinatura = contexto["assinatura"]
    assinatura.refresh_from_db()
    assert assinatura.estado == Assinatura.Estado.ATIVA
    assert assinatura.confirmada
    assert assinatura.historico.filter(estado_novo__confirmada=True).exists()


@given("que um evento de pagamento confirmado já foi processado")
def processado(contexto):
    confirmar(contexto)
    contexto["historico"] = list(contexto["assinatura"].historico.values())


@when("o gateway reenvia a mesma notificação autenticada")
def reenviar(contexto):
    confirmar(contexto)


@then("o evento é registrado como duplicado e o processamento anterior é preservado")
def duplicado(contexto):
    evento = WebhookRecebido.objects.get(id_externo=contexto["payload"]["id_externo"])
    assert evento.duplicado and evento.processado
    assert evento.resultado == "processado"
    assert [entrega["resultado"] for entrega in evento.entregas] == ["processado", "duplicado"]


@then("nenhum efeito duplicado ocorre na assinatura")
def sem_duplicacao(contexto):
    assert Pagamento.objects.filter(assinatura=contexto["assinatura"]).count() == 1
    assert list(contexto["assinatura"].historico.values()) == contexto["historico"]


@when("chega uma notificação sem autenticação válida")
def sem_autenticacao(contexto):
    contexto["historico"] = list(contexto["assinatura"].historico.values())
    enviar(contexto, token="")


@then("ela é rejeitada e nada é processado")
def rejeitada(contexto):
    assert contexto["resposta"].status_code == 403
    assert not Pagamento.objects.exists()
    evento = WebhookRecebido.objects.get()
    assert not evento.autenticado and not evento.processado
    assert evento.resultado == "autenticacao_invalida"
    assert list(contexto["assinatura"].historico.values()) == contexto["historico"]


@when("a assinatura é suspensa por inadimplência")
def suspender(contexto):
    mudar_estado(assinatura=contexto["assinatura"], novo_estado=Assinatura.Estado.SUSPENSA)


@then("o estado da assinatura muda para suspensa")
def suspensa(contexto):
    contexto["assinatura"].refresh_from_db()
    assert contexto["assinatura"].estado == Assinatura.Estado.SUSPENSA


@then("nenhum dado da organização, unidades ou registros é excluído")
@then("os dados da organização permanecem íntegros e preservados")
def preservados(contexto):
    assinatura = contexto["assinatura"]
    assert Organizacao.objects.filter(
        pk=assinatura.organizacao_id, nome="Clínica sintética"
    ).exists()
    assert Unidade.objects.filter(pk=contexto["unidade"].pk, nome="Unidade sintética").exists()
    assert assinatura.historico.filter(tipo="contratacao").exists()


@then("as restrições de acesso aplicadas seguem a configuração definida")
def restricoes(contexto):
    assinatura = contexto["assinatura"]
    assert not acesso_permitido(assinatura=assinatura)
    assinatura.plano.bloquear_acesso_suspensa = False
    assinatura.plano.save()
    assert acesso_permitido(assinatura=assinatura)


@when("a assinatura é cancelada")
def cancelar(contexto):
    mudar_estado(assinatura=contexto["assinatura"], novo_estado=Assinatura.Estado.CANCELADA)


@then("o estado muda para cancelada com registro no histórico")
def cancelada(contexto):
    assinatura = contexto["assinatura"]
    assinatura.refresh_from_db()
    assert assinatura.estado == Assinatura.Estado.CANCELADA
    assert assinatura.historico.filter(
        estado_anterior__estado="ativa", estado_novo__estado="cancelada"
    ).exists()


@when("plano, assinatura ou cobrança sofrem alterações")
def alterar(contexto):
    assinatura = contexto["assinatura"]
    assinatura.plano.preco_base = Decimal("140")
    assinatura.plano.save()
    assinatura.valor_cobranca = Decimal("140")
    assinatura.save()
    suspender(contexto)


@then("cada alteração é registrada no histórico com estado anterior e novo")
def historico(contexto):
    for tipo in ("plano", "cobranca", "assinatura"):
        registros = contexto["assinatura"].historico.filter(tipo=tipo)
        assert registros.exists()
        for registro in registros:
            assert registro.estado_anterior
            assert registro.estado_novo
            assert registro.estado_anterior != registro.estado_novo


@pytest.mark.parametrize("token", ["incorreto", ""])
def test_rejeicao_nao_reserva_chave(monkeypatch, settings, token):
    contexto = preparar(monkeypatch, settings)
    enviar(contexto, token)
    assert contexto["resposta"].status_code == 403
    confirmar(contexto)
    assert Pagamento.objects.count() == 1


def test_pagamento_reativa_suspensa(monkeypatch, settings):
    contexto = preparar(monkeypatch, settings)
    suspender(contexto)
    confirmar(contexto)
    assinatura_confirmada(contexto)


def test_segredo_vazio_rejeita(monkeypatch, settings):
    contexto = preparar(monkeypatch, settings)
    monkeypatch.setenv("WEBHOOK_SECRET", "")
    enviar(contexto)
    assert contexto["resposta"].status_code == 403
    assert not Pagamento.objects.exists()


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("tipo", "desconhecido"),
        ("valor", "-1"),
        ("assinatura_id", 999999),
        ("organizacao_id", 999999),
    ],
)
def test_evento_invalido_nao_altera_assinatura(monkeypatch, settings, campo, valor):
    contexto = preparar(monkeypatch, settings)
    anterior = list(contexto["assinatura"].historico.values())
    contexto["payload"][campo] = valor
    enviar(contexto)
    assert contexto["resposta"].status_code == 400
    assert not Pagamento.objects.exists()
    assert not WebhookRecebido.objects.get().processado
    assert list(contexto["assinatura"].historico.values()) == anterior


@pytest.mark.parametrize("token", ["", "segredo-sintetico-teste", "segredo-sintetico-testesX"])
def test_qa_compara_token_antes_de_persistir(monkeypatch, settings, token):
    from apps.organizacoes import views_webhook

    contexto = preparar(monkeypatch, settings)
    comparacoes = []
    gravacoes = []

    def comparar(recebido, esperado):
        comparacoes.append((recebido, esperado))
        return compare_digest(recebido, esperado)

    def conferir_gravacao(sender, instance, **kwargs):
        assert comparacoes == [(token.encode(), b"segredo-sintetico-testes")]
        assert not instance.autenticado
        assert not instance.processado
        gravacoes.append(instance)

    monkeypatch.setattr(views_webhook, "compare_digest", comparar)
    pre_save.connect(conferir_gravacao, sender=WebhookRecebido)
    try:
        enviar(contexto, token)
    finally:
        pre_save.disconnect(conferir_gravacao, sender=WebhookRecebido)
    assert contexto["resposta"].status_code == 403
    assert len(gravacoes) == 1
    assert not Pagamento.objects.exists()
    assert not WebhookRecebido.objects.filter(autenticado=True).exists()


@pytest.mark.parametrize("autenticado", [False, True])
def test_qa_json_malformado_nao_processa(monkeypatch, settings, autenticado):
    contexto = preparar(monkeypatch, settings)
    anterior = list(contexto["assinatura"].historico.values())
    resposta = contexto["cliente"].post(
        "/api/webhooks/pagamento/",
        '{"id_externo":',
        content_type="application/json",
        HTTP_X_WEBHOOK_TOKEN="segredo-sintetico-testes" if autenticado else "",
    )
    assert resposta.status_code == (400 if autenticado else 403)
    evento = WebhookRecebido.objects.get()
    assert evento.resultado == "json_invalido"
    assert not evento.processado
    assert not Pagamento.objects.exists()
    assert list(contexto["assinatura"].historico.values()) == anterior


@pytest.mark.parametrize("payload", [[], {}, {"id_externo": ["invasao"]}])
def test_qa_payload_malicioso_nao_processa(monkeypatch, settings, payload):
    contexto = preparar(monkeypatch, settings)
    anterior = list(contexto["assinatura"].historico.values())
    contexto["payload"] = payload
    enviar(contexto)
    assert contexto["resposta"].status_code == 400
    assert not Pagamento.objects.exists()
    evento = WebhookRecebido.objects.get()
    assert evento.payload == payload
    assert not evento.processado
    assert list(contexto["assinatura"].historico.values()) == anterior


@pytest.mark.parametrize("campo", ["assinatura_id", "organizacao_id"])
def test_qa_identificador_decimal_textual_nao_causa_erro_500(monkeypatch, settings, campo):
    contexto = preparar(monkeypatch, settings)
    contexto["cliente"].raise_request_exception = False
    contexto["payload"][campo] = f"{contexto['payload'][campo]}.0"
    enviar(contexto)
    assert contexto["resposta"].status_code in (200, 400)
    if contexto["resposta"].status_code == 400:
        assert not Pagamento.objects.exists()
    else:
        assert Pagamento.objects.filter(assinatura=contexto["assinatura"]).count() == 1


def test_qa_id_externo_ausente_nao_processa(monkeypatch, settings):
    contexto = preparar(monkeypatch, settings)
    del contexto["payload"]["id_externo"]
    anterior = list(contexto["assinatura"].historico.values())
    enviar(contexto)
    assert contexto["resposta"].status_code == 400
    assert "id_externo" in contexto["resposta"].data
    assert not Pagamento.objects.exists()
    assert not WebhookRecebido.objects.get().processado
    assert list(contexto["assinatura"].historico.values()) == anterior


def test_qa_id_externo_reentrega_invalida_depois_valida_processa(monkeypatch, settings):
    contexto = preparar(monkeypatch, settings)
    payload_valido = dict(contexto["payload"])
    contexto["payload"]["assinatura_id"] = 999999
    enviar(contexto)
    assert contexto["resposta"].status_code == 400
    contexto["payload"] = payload_valido
    enviar(contexto)
    assert contexto["resposta"].status_code == 200
    assert Pagamento.objects.filter(id_externo=payload_valido["id_externo"]).count() == 1
    evento = WebhookRecebido.objects.get(id_externo=payload_valido["id_externo"])
    assert evento.processado
    assert [entrega["resultado"] for entrega in evento.entregas] == [
        "evento_invalido",
        "processado",
    ]


def test_qa_evento_desconhecido_preserva_estado_suspenso(monkeypatch, settings):
    contexto = preparar(monkeypatch, settings)
    suspender(contexto)
    anterior = list(contexto["assinatura"].historico.values())
    contexto["payload"]["tipo"] = "cancelar_todas_assinaturas"
    enviar(contexto)
    assert contexto["resposta"].status_code == 400
    contexto["assinatura"].refresh_from_db()
    assert contexto["assinatura"].estado == Assinatura.Estado.SUSPENSA
    assert not Pagamento.objects.exists()
    assert not WebhookRecebido.objects.get().processado
    assert list(contexto["assinatura"].historico.values()) == anterior
