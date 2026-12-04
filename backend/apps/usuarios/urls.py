"""Rotas do app de usuários (autenticação)."""

from django.urls import path

from apps.usuarios.views import login, logout, me
from apps.usuarios.views_admin import (
    AdminPerfisView,
    AdminPermissoesIndividuaisView,
    AdminUsuariosView,
    AdminVinculosView,
)
from apps.usuarios.views_convite import aceitar_convite, detalhar_convite

urlpatterns = [
    path("auth/login/", login, name="autenticacao-login"),
    path("auth/convite/<uuid:token>/", detalhar_convite, name="convite-detalhe"),
    path("auth/convite/<uuid:token>/aceitar/", aceitar_convite, name="convite-aceitar"),
    path("auth/logout/", logout, name="autenticacao-logout"),
    path("auth/me/", me, name="autenticacao-me"),
    path("usuarios/admin/usuarios/", AdminUsuariosView.as_view(), name="admin-usuarios"),
    path("usuarios/admin/vinculos/", AdminVinculosView.as_view(), name="admin-vinculos"),
    path("usuarios/admin/perfis/", AdminPerfisView.as_view(), name="admin-perfis"),
    path(
        "usuarios/admin/permissoes-individuais/",
        AdminPermissoesIndividuaisView.as_view(),
        name="admin-permissoes-individuais",
    ),
]
