from celery import shared_task


@shared_task
def somar(valor_a: int, valor_b: int) -> int:
    return valor_a + valor_b
