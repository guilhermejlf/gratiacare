"""Registros financeiros e recepção idempotente de eventos do gateway."""

from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone

from apps.comum.modelos import ModeloTenant
from apps.organizacoes.modelos_planos import Assinatura
from apps.organizacoes.servicos_assinatura import confirmar_assinatura


class Pagamento(ModeloTenant):
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao",
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name="organização",
    )
    assinatura = models.ForeignKey(Assinatura, on_delete=models.PROTECT, related_name="pagamentos")
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=30, default="confirmado")
    id_externo = models.CharField(max_length=200, unique=True)
    quando = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "payments"

    def clean(self):
        super().clean()
        if self.assinatura.organizacao_id != self.organizacao_id:
            raise ValidationError("Assinatura de outra organização.")
        if self.valor < 0:
            raise ValidationError("Valor não pode ser negativo.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class WebhookRecebido(models.Model):
    """Uma chave canônica por evento; reenvios incrementam o contador sob bloqueio.

    Rejeições não reservam a chave externa para impedir envenenamento por terceiros.
    O histórico de entregas conserva payload e resultado de cada tentativa.
    """

    id_externo = models.CharField(max_length=200, unique=True, null=True)
    payload = models.JSONField(default=dict)
    autenticado = models.BooleanField(default=False)
    processado = models.BooleanField(default=False)
    duplicado = models.BooleanField(default=False)
    resultado = models.CharField(max_length=100, default="recebido")
    entregas = models.JSONField(default=list)
    quando = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "payment_webhooks"


def registrar_rejeicao(payload, resultado):
    WebhookRecebido.objects.create(payload=payload, resultado=resultado)


@transaction.atomic
def processar_evento(payload):
    """Serializa reenvios pela chave única e publica todos os efeitos atomicamente."""
    id_externo = payload.get("id_externo") if isinstance(payload, dict) else None
    if not id_externo:
        WebhookRecebido.objects.create(
            payload=payload if isinstance(payload, dict) else {},
            autenticado=True,
            resultado="evento_invalido",
        )
        return "evento_invalido"
    evento, _ = WebhookRecebido.objects.get_or_create(
        id_externo=id_externo, defaults={"payload": payload, "autenticado": True}
    )
    evento = WebhookRecebido.objects.select_for_update().get(pk=evento.pk)
    if evento.processado:
        evento.duplicado = True
        evento.entregas.append({"payload": payload, "resultado": "duplicado"})
        evento.save(update_fields=["duplicado", "entregas"])
        return "duplicado"
    try:
        with transaction.atomic():
            assinatura = Assinatura.objects.select_for_update().get(
                pk=payload["assinatura_id"], organizacao_id=payload["organizacao_id"]
            )
            confirmar_assinatura(assinatura=assinatura)
            Pagamento.objects.create(
                organizacao_id=assinatura.organizacao_id,
                assinatura=assinatura,
                valor=payload["valor"],
                id_externo=payload["id_externo"],
            )
    except (Assinatura.DoesNotExist, ValidationError, TypeError, ValueError, KeyError):
        evento.resultado = "evento_invalido"
    else:
        evento.processado = True
        evento.resultado = "processado"
    evento.entregas.append({"payload": payload, "resultado": evento.resultado})
    evento.save()
    return evento.resultado
