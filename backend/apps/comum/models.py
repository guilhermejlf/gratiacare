"""Ponto de entrada de models do app `comum`.

O Django só cria content types (post_migrate de `contenttypes`) para apps
cujo `models_module` existe. `comum` só tem models abstratos (sem content
type próprio), mas o módulo é mantido por simetria e para futuros models
concretos.
"""

from apps.comum.modelos import MetaModeloTenant, ModeloTenant

__all__ = ["MetaModeloTenant", "ModeloTenant"]
