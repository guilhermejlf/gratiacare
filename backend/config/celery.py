import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

aplicacao = Celery("gratiacare")
aplicacao.config_from_object("django.conf:settings", namespace="CELERY")
aplicacao.autodiscover_tasks()
