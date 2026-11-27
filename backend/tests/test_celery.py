import pytest
from celery.result import EagerResult
from django.conf import settings

from apps.comum.tasks import somar
from config import aplicacao_celery


@pytest.fixture
def execucao_eager(settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    settings.CELERY_TASK_EAGER_PROPAGATES = True


def test_tarefa_exemplo_executada_em_modo_eager(execucao_eager):
    resultado = somar.delay(2, 3)

    assert isinstance(resultado, EagerResult)
    assert resultado.successful()
    assert resultado.get() == 5


def test_broker_e_resultados_usam_redis_do_ambiente():
    assert aplicacao_celery.conf.broker_url == settings.REDIS_URL
    assert aplicacao_celery.conf.result_backend == settings.REDIS_URL
    assert not aplicacao_celery.conf.task_always_eager


def test_descoberta_da_tarefa_no_aplicativo():
    aplicacao_celery.autodiscover_tasks(force=True)

    assert aplicacao_celery.main == "gratiacare"
    assert "apps.comum.tasks.somar" in aplicacao_celery.tasks
    assert aplicacao_celery.tasks["apps.comum.tasks.somar"].app is aplicacao_celery


def test_eager_propaga_excecao_de_tipo_invalido(execucao_eager):
    with pytest.raises(TypeError):
        somar.delay("a", None)


def test_tarefa_exemplo_com_numeros_negativos(execucao_eager):
    resultado = somar.delay(-2, -3)

    assert resultado.get() == -5
