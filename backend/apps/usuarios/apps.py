from django.apps import AppConfig


class UsuariosConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.usuarios"
    label = "usuarios"
    verbose_name = "Usuários"

    def ready(self) -> None:
        from apps.usuarios import modelos  # noqa: F401
