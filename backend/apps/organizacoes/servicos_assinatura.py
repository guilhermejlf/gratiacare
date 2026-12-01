"""Operações comerciais atômicas; confirmação é fornecida por integração confiável."""

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.organizacoes.modelos_planos import Assinatura, Plano


@transaction.atomic
def contratar_assinatura(*, organizacao, plano: Plano, confirmada: bool = False) -> Assinatura:
    """Contrata com trial congelado na contratação ou aguarda ativação suspensa."""
    estado = Assinatura.Estado.SUSPENSA
    if plano.dias_teste:
        estado = Assinatura.Estado.TESTE
    elif confirmada and plano.ativacao_automatica:
        estado = Assinatura.Estado.ATIVA
    return Assinatura.objects.create(
        organizacao=organizacao,
        plano=plano,
        estado=estado,
        confirmada=confirmada,
        valor_cobranca=plano.preco_base,
    )


@transaction.atomic
def mudar_estado(*, assinatura: Assinatura, novo_estado: str, manual: bool = False) -> Assinatura:
    """Aplica uma transição sobre a versão bloqueada, sem excluir dados."""
    atual = Assinatura.objects.select_for_update().get(
        pk=assinatura.pk, organizacao_id=assinatura.organizacao_id
    )
    if novo_estado == Assinatura.Estado.ATIVA:
        if not atual.confirmada:
            raise ValidationError("Ativação exige confirmação comercial ou pagamento.")
        if not atual.plano.ativacao_automatica and not manual:
            raise ValidationError("O plano exige ativação manual.")
    if novo_estado == atual.estado:
        raise ValidationError("A assinatura já está nesse estado.")
    atual.estado = novo_estado
    atual.save()
    return atual


@transaction.atomic
def confirmar_assinatura(*, assinatura: Assinatura) -> Assinatura:
    """Ponto de integração para confirmação comercial/pagamento (ORG-022)."""
    atual = Assinatura.objects.select_for_update().get(
        pk=assinatura.pk, organizacao_id=assinatura.organizacao_id
    )
    if atual.estado == Assinatura.Estado.CANCELADA:
        raise ValidationError("Assinatura cancelada não pode ser confirmada.")
    atual.confirmada = True
    atual.save()
    if atual.plano.ativacao_automatica and atual.estado != Assinatura.Estado.ATIVA:
        return mudar_estado(assinatura=atual, novo_estado=Assinatura.Estado.ATIVA)
    return atual


@transaction.atomic
def alterar_plano(*, assinatura: Assinatura, plano: Plano) -> Assinatura:
    """Troca plano sem reiniciar o trial originalmente contratado."""
    atual = Assinatura.objects.select_for_update().get(
        pk=assinatura.pk, organizacao_id=assinatura.organizacao_id
    )
    if atual.estado == Assinatura.Estado.CANCELADA:
        raise ValidationError("Assinatura cancelada não pode mudar de plano.")
    atual.plano = plano
    atual.valor_cobranca = plano.preco_base
    atual.save()
    return atual


def acesso_permitido(*, assinatura: Assinatura) -> bool:
    """Política comercial de acesso sem apagar dados do tenant."""
    if assinatura.estado == Assinatura.Estado.CANCELADA:
        return False
    if assinatura.estado == Assinatura.Estado.SUSPENSA:
        return not assinatura.plano.bloquear_acesso_suspensa
    return assinatura.estado != Assinatura.Estado.TESTE or assinatura.em_periodo_teste()
