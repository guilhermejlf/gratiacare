"""Views públicas de utilidade compartilhada."""

from django.db import connection
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.response import Response


@api_view(["GET"])
@authentication_classes([])
@permission_classes([])
def saude(request):
    """Endpoint público de saúde: serviço de pé e banco conectado."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return Response({"status": "disponivel", "banco": "conectado"})
