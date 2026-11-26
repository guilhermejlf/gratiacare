"""Configuração compartilhada dos testes.

Define valores sintéticos (não secretos) para as variáveis de ambiente
exigidas por `config.settings`, permitindo rodar `pytest` fora do
container sem configurar nada. No container, as variáveis do
docker-compose prevalecem.
"""

import os

_VALORES_SINTETICOS = {
    "DJANGO_SECRET_KEY": "chave-sintetica-exclusiva-dos-testes",
    "DJANGO_DEBUG": "false",
    "DJANGO_ALLOWED_HOSTS": "localhost,127.0.0.1,testserver",
    "DATABASE_URL": "postgres://postgres:postgres@db:5432/postgres",
    "REDIS_URL": "redis://redis:6379/15",
}

for _variavel, _valor in _VALORES_SINTETICOS.items():
    os.environ.setdefault(_variavel, _valor)
