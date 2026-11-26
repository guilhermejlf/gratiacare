"""Rotas do app comum."""

from django.urls import path

from apps.comum.views import saude

urlpatterns = [
    path("saude/", saude, name="saude"),
]
