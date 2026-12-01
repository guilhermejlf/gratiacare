"""Validação de CPF e CNPJ com dígitos verificadores, sem dependência externa."""

import re

from django.core.exceptions import ValidationError


def normalizar_documento(documento: str) -> str:
    """Remove somente máscaras canônicas; preserva entradas inválidas para rejeição."""
    if re.fullmatch(
        r"(?:[0-9]{11}|[0-9]{14}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|"
        r"[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2})",
        documento,
    ):
        return re.sub(r"[./-]", "", documento)
    return documento


def _digito(base: str, pesos: list[int]) -> int:
    soma = sum(int(numero) * peso for numero, peso in zip(base, pesos, strict=True))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def cpf_valido(documento: str) -> bool:
    digitos = normalizar_documento(documento)
    if not re.fullmatch(r"[0-9]{11}", digitos) or len(set(digitos)) == 1:
        return False
    primeiro = _digito(digitos[:9], list(range(10, 1, -1)))
    segundo = _digito(digitos[:10], list(range(11, 1, -1)))
    return digitos[9:] == f"{primeiro}{segundo}"


def cnpj_valido(documento: str) -> bool:
    digitos = normalizar_documento(documento)
    if not re.fullmatch(r"[0-9]{14}", digitos) or len(set(digitos)) == 1:
        return False
    primeiro = _digito(digitos[:12], [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    segundo = _digito(digitos[:13], [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    return digitos[12:] == f"{primeiro}{segundo}"


def validar_cpf(documento: str) -> None:
    if not cpf_valido(documento):
        raise ValidationError("CPF inválido.")


def validar_cnpj(documento: str) -> None:
    if not cnpj_valido(documento):
        raise ValidationError("CNPJ inválido.")
