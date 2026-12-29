"""Ponto de entrada de models do app `usuarios`.

O Django só cria content types (post_migrate de `contenttypes`) para apps
cujo `models_module` existe. Como os models vivem em `modelos*.py`, este
módulo os reexporta explicitamente para que `app_config.models_module`
seja verdadeiro.
"""

from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_permissoes import (
    Perfil,
    PerfilPermissao,
    Permissao,
    PermissaoIndividual,
)
from apps.usuarios.modelos_sessoes import RegistroAcesso, SessaoUsuario
from apps.usuarios.modelos_vinculos import VinculoOrganizacao, VinculoUnidade

__all__ = [
    "Perfil",
    "PerfilPermissao",
    "Permissao",
    "PermissaoIndividual",
    "RegistroAcesso",
    "SessaoUsuario",
    "Usuario",
    "VinculoOrganizacao",
    "VinculoUnidade",
]
