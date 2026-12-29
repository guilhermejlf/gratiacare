"""Configuração do projeto por variáveis de ambiente."""

from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

ambiente = environ.Env()
for variavel in (
    "DJANGO_SECRET_KEY",
    "DJANGO_DEBUG",
    "DJANGO_ALLOWED_HOSTS",
    "DATABASE_URL",
    "REDIS_URL",
):
    if not ambiente(variavel):
        raise ImproperlyConfigured(f"A variável obrigatória {variavel} está vazia.")

SECRET_KEY = ambiente("DJANGO_SECRET_KEY")
DEBUG = ambiente.bool("DJANGO_DEBUG")
ALLOWED_HOSTS = ambiente.list("DJANGO_ALLOWED_HOSTS")
DATABASES = {"default": ambiente.db("DATABASE_URL")}
REDIS_URL = ambiente("REDIS_URL")
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL

CANAL_NOTIFICACAO = ambiente(
    "CANAL_NOTIFICACAO", default="apps.comum.integracoes.notificacao.NotificacaoSimulada"
)
PROVEDOR_PAGAMENTO = ambiente(
    "PROVEDOR_PAGAMENTO", default="apps.comum.integracoes.pagamento.PagamentoSimulado"
)

# Origens permitidas para CORS, lista separada por vírgula na variável
# CORS_ALLOWED_ORIGINS (ex.: http://localhost:5173). Vazio por padrão:
# nenhuma origem externa é autorizada sem configuração explícita.
CORS_ALLOWED_ORIGINS = ambiente.list("CORS_ALLOWED_ORIGINS", default=[])

INSTALLED_APPS = [
    # Antes do admin: o modelo de usuário é registrado no ready(), que
    # precisa rodar antes do autodiscover do admin (get_user_model).
    "apps.usuarios.apps.UsuariosConfig",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "corsheaders",
    "apps.comum.apps.ComumConfig",
    "apps.organizacoes",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.usuarios.modelos_sessoes.AutenticacaoTokenSessao",
    ],
}

# Modelo de usuário customizado: e-mail é o identificador de login.
AUTH_USER_MODEL = "usuarios.Usuario"

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
