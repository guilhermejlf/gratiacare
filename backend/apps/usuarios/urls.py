"""Rotas do app de usuários (autenticação)."""

from django.urls import path

from apps.usuarios.views import login, logout, me

urlpatterns = [
    path("auth/login/", login, name="autenticacao-login"),
    path("auth/logout/", logout, name="autenticacao-logout"),
    path("auth/me/", me, name="autenticacao-me"),
]
