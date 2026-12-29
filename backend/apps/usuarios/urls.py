"""Rotas do app de usuários (autenticação)."""

from django.urls import path

from apps.usuarios.views import login, logout
from apps.usuarios.views_admin import (
    AdminPerfisView,
    AdminPermissoesIndividuaisView,
    AdminUsuariosView,
    AdminVinculosView,
)
from apps.usuarios.views_contexto import (
    ContextoTrabalhoView,
    com_contexto_trabalho,
    me_com_contexto,
)
from apps.usuarios.views_convite import aceitar_convite, detalhar_convite
from apps.usuarios.views_sessoes import encerrar_sessao_especifica, listar_sessoes

urlpatterns = [
    path("auth/login/", login, name="autenticacao-login"),
    path("auth/convite/<uuid:token>/", detalhar_convite, name="convite-detalhe"),
    path("auth/convite/<uuid:token>/aceitar/", aceitar_convite, name="convite-aceitar"),
    path("auth/logout/", logout, name="autenticacao-logout"),
    path("auth/sessoes/", listar_sessoes, name="sessoes-lista"),
    path(
        "auth/sessoes/<int:sessao_id>/",
        encerrar_sessao_especifica,
        name="sessao-encerrar-delete",
    ),
    path(
        "auth/sessoes/<int:sessao_id>/encerrar/",
        encerrar_sessao_especifica,
        name="sessao-encerrar",
    ),
    path("auth/contexto/", ContextoTrabalhoView.as_view(), name="contexto-trabalho"),
    path("auth/me/", me_com_contexto, name="autenticacao-me"),
    path(
        "usuarios/admin/usuarios/",
        com_contexto_trabalho(AdminUsuariosView.as_view()),
        name="admin-usuarios",
    ),
    path(
        "usuarios/admin/vinculos/",
        com_contexto_trabalho(AdminVinculosView.as_view()),
        name="admin-vinculos",
    ),
    path(
        "usuarios/admin/perfis/",
        com_contexto_trabalho(AdminPerfisView.as_view()),
        name="admin-perfis",
    ),
    path(
        "usuarios/admin/permissoes-individuais/",
        com_contexto_trabalho(AdminPermissoesIndividuaisView.as_view()),
        name="admin-permissoes-individuais",
    ),
]
