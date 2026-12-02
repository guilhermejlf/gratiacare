"""Webhook autenticado pelo header X-Webhook-Token, comparado em tempo constante.

WEBHOOK_SECRET é lido do ambiente; vazio desabilita o recebimento. Exige HTTPS
na implantação. O payload contratual contém apenas metadados comerciais.
"""

import os
from secrets import compare_digest

from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.exceptions import ParseError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.organizacoes.modelos_pagamento import processar_evento, registrar_rejeicao


class EventoPagamentoSerializer(serializers.Serializer):
    id_externo = serializers.CharField(max_length=200)
    tipo = serializers.ChoiceField(choices=["pagamento_confirmado"])
    assinatura_id = serializers.IntegerField(min_value=1)
    organizacao_id = serializers.IntegerField(min_value=1)
    valor = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def receber_pagamento(request):
    segredo = os.environ.get("WEBHOOK_SECRET", "")
    token = request.headers.get("X-Webhook-Token", "")
    autenticado = bool(segredo) and compare_digest(token.encode(), segredo.encode())
    try:
        payload = request.data
    except ParseError:
        registrar_rejeicao({}, "json_invalido")
        return Response(status=400 if autenticado else 403)
    if not autenticado:
        registrar_rejeicao(payload, "autenticacao_invalida")
        return Response(status=403)
    serializer = EventoPagamentoSerializer(data=payload)
    if not serializer.is_valid():
        from apps.organizacoes.modelos_pagamento import WebhookRecebido

        WebhookRecebido.objects.create(
            payload=payload, autenticado=True, resultado="payload_invalido"
        )
        return Response(serializer.errors, status=400)
    # Preserva a representação JSON original (Decimal do serializer não é serializável).
    resultado = processar_evento(payload)
    return Response({"resultado": resultado}, status=400 if resultado == "evento_invalido" else 200)
