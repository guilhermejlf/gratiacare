"""Verificações do contrato de configuração com valores sintéticos."""

import os
import subprocess
import sys
import unittest
from pathlib import Path


class TestesConfiguracao(unittest.TestCase):
    def setUp(self):
        self.ambiente = {
            "DJANGO_SECRET_KEY": "chave-sintetica-exclusiva-dos-testes",
            "DJANGO_DEBUG": "false",
            "DJANGO_ALLOWED_HOSTS": "localhost,127.0.0.1",
            "DATABASE_URL": "postgres://teste:teste@db:5432/teste",
            "REDIS_URL": "redis://redis:6379/15",
        }
        # Windows precisa desta variável para inicializar o interpretador.
        if "SYSTEMROOT" in os.environ:
            self.ambiente["SYSTEMROOT"] = os.environ["SYSTEMROOT"]

    def executar(self, codigo, ambiente):
        return subprocess.run(
            [sys.executable, "-c", codigo],
            cwd=Path(__file__).resolve().parent.parent,
            env=ambiente,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_variaveis_obrigatorias_ausentes_ou_vazias(self):
        for variavel in self.ambiente.keys() - {"SYSTEMROOT"}:
            for valor in (None, ""):
                with self.subTest(variavel=variavel, valor=valor):
                    ambiente = self.ambiente.copy()
                    if valor is None:
                        ambiente.pop(variavel)
                    else:
                        ambiente[variavel] = valor
                    resultado = self.executar("import config.settings", ambiente)
                    self.assertNotEqual(resultado.returncode, 0)
                    self.assertIn("ImproperlyConfigured", resultado.stderr)
                    self.assertIn(variavel, resultado.stderr)

    def test_configuracao_valida_e_debug_convertido(self):
        for valor, esperado in (("false", False), ("true", True)):
            with self.subTest(debug=valor):
                ambiente = self.ambiente | {"DJANGO_DEBUG": valor}
                resultado = self.executar(
                    "import django; django.setup(); "
                    "from django.conf import settings; "
                    "from django.apps import apps; "
                    f"assert settings.DEBUG is {esperado}; "
                    "assert settings.ALLOWED_HOSTS == ['localhost', '127.0.0.1']; "
                    "assert settings.DATABASES['default']['ENGINE'] == "
                    "'django.db.backends.postgresql'; "
                    "assert settings.REDIS_URL == 'redis://redis:6379/15'; "
                    "assert apps.get_app_config('comum').name == 'apps.comum'",
                    ambiente | {"DJANGO_SETTINGS_MODULE": "config.settings"},
                )
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
