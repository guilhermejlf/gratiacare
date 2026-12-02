"""Verificação e registro transacionais dos limites comerciais."""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.organizacoes.modelos import Organizacao, Unidade
from apps.organizacoes.modelos_planos import Assinatura, Plano
from apps.organizacoes.modelos_uso import RegistroUso


@transaction.atomic
def verificar_inclusao(
    *, organizacao: Organizacao, recurso: str, quantidade: int = 1
) -> RegistroUso:
    """Autoriza e registra o total projetado; o chamador deve persistir na mesma transação.

    Unidades usam a contagem real, incluindo cadastros anteriores ao acompanhamento.
    Outros módulos devem passar todas as inclusões pelo serviço. Organizações legadas
    sem contratação permanecem sem limite; assinaturas inativas não autorizam inclusão.
    O retorno sinaliza explicitamente excedentes pela propriedade ``alerta``.
    """
    if recurso not in RegistroUso.Recurso.values:
        raise ValidationError({"recurso": "Recurso desconhecido."})
    if not isinstance(quantidade, int) or isinstance(quantidade, bool) or quantidade < 1:
        raise ValidationError({"quantidade": "Informe uma quantidade inteira positiva."})
    Organizacao.objects.select_for_update().get(pk=organizacao.pk)
    assinaturas = Assinatura.objects.filter(organizacao=organizacao)
    assinatura = (
        assinaturas.filter(estado=Assinatura.Estado.ATIVA, inicio__lte=timezone.localdate())
        .order_by("-inicio", "-pk")
        .first()
    )
    if assinatura is None:
        assinatura = (
            assinaturas.filter(estado=Assinatura.Estado.TESTE, inicio__lte=timezone.localdate())
            .order_by("-inicio", "-pk")
            .first()
        )
        if assinatura is not None and not assinatura.em_periodo_teste():
            assinatura = None
    if assinatura is None and assinaturas.exists():
        raise ValidationError({"assinatura": "Não há assinatura ativa para inclusão."})

    if recurso == RegistroUso.Recurso.UNIDADE:
        atual = Unidade.objects.filter(organizacao=organizacao).count()
    else:
        ultimo = RegistroUso.objects.filter(organizacao=organizacao, recurso=recurso).last()
        atual = ultimo.quantidade if ultimo else 0
    total = atual + quantidade
    excedido = False
    if assinatura is not None:
        plano = assinatura.plano
        limites = {
            "unidade": "limite_unidades",
            "profissional": "limite_profissionais",
            "usuario": "limite_usuarios",
        }
        if plano.politica_limite not in Plano.PoliticaLimite.values:
            raise ValidationError({"politica_limite": "Política comercial desconhecida."})
        excedido = not plano.quantidade_permitida(limites[recurso], total)
        if excedido and plano.politica_limite == Plano.PoliticaLimite.BLOQUEAR:
            campo = limites[recurso].removeprefix("limite_")
            raise ValidationError({campo: "Limite contratado atingido."})
    return RegistroUso.objects.create(
        organizacao=organizacao, recurso=recurso, quantidade=total, alerta=excedido
    )
