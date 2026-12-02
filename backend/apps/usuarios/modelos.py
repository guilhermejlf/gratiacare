"""Modelos do app de usuários."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Usuário da plataforma.

    O e-mail é o identificador de login (`USERNAME_FIELD`), único por
    requisito de autenticação. O campo `username` do `AbstractUser` é
    mantido apenas por compatibilidade com o framework (admin,
    `createsuperuser`), não sendo usado para login.
    """

    email = models.EmailField("e-mail", unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        verbose_name = "usuário"
        verbose_name_plural = "usuários"
