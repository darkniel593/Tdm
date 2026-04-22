"""
Módulo que contiene los detectores de datos sensibles.

Provee funciones utilitarias que utilizan expresiones regulares y algoritmos 
específicos para identificar posibles datos críticos, tales como correos electrónicos,
números de teléfono ecuatorianos y cédulas de identidad ecuatorianas.
"""
from __future__ import annotations

import re


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_EC_REGEX = re.compile(r"^09\d{8}$")
DIGITS_REGEX = re.compile(r"^\d+$")


def is_email(value: str) -> bool:
    """
    Determina si un valor coincide con el formato estándar de un correo electrónico.

    Args:
        value (str): Valor numérico o cadena de texto a evaluar.

    Returns:
        bool: True si el valor es un correo electrónico válido, False en caso contrario.
    """
    if value is None:
        return False
    return bool(EMAIL_REGEX.match(str(value).strip()))


def is_ec_phone(value: str) -> bool:
    """
    Determina si un valor coincide con el formato de un número de teléfono móvil en Ecuador.

    El formato esperado es: 09 seguido de 8 dígitos adicionales (Ej. 0912345678).

    Args:
        value (str): Valor numérico o cadena de texto a evaluar.

    Returns:
        bool: True si el valor es un celular ecuatoriano válido, False en caso contrario.
    """
    if value is None:
        return False
    return bool(PHONE_EC_REGEX.match(str(value).strip()))


def _is_digits(value: str, expected_length: int) -> bool:
    """
    Valida que un valor contenga exclusivamente dígitos y tenga la longitud esperada.

    Args:
        value (str): Valor a evaluar.
        expected_length (int): Longitud requerida.

    Returns:
        bool: True si el valor es numérico y cumple la longitud.
    """
    if value is None:
        return False

    value = str(value).strip()
    return len(value) == expected_length and bool(DIGITS_REGEX.match(value))


def validate_ec_cedula(value: str) -> bool:
    """
    Valida si un valor corresponde a un número de cédula de identidad ecuatoriana real.

    Utiliza el algoritmo de validación de módulo 10 documentado para verificar el décimo 
    dígito (dígito verificador) de la cédula, y comprueba que el código de provincia 
    y el tercer dígito sean correctos.

    Args:
        value (str): La cédula ecuatoriana a validar (puede incluir ceros a la izquierda).

    Returns:
        bool: True si la cédula es sintácticamente y lógicamente válida, False en caso contrario.
    """
    if not _is_digits(value, 10):
        return False

    value = str(value).strip()

    province_code = int(value[:2])
    third_digit = int(value[2])

    # Ecuador tiene 24 provincias
    if province_code < 1 or province_code > 24:
        return False

    # El tercer dígito para personas naturales es menor a 6
    if third_digit >= 6:
        return False

    digits = list(map(int, value))
    total = 0

    # Algoritmo de Módulo 10 para los 9 primeros dígitos
    for i in range(9):
        num = digits[i]
        if i % 2 == 0:
            num *= 2
            if num > 9:
                num -= 9
        total += num

    verifier = (10 - (total % 10)) % 10
    return verifier == digits[9]


def validate_ec_ruc_natural(value: str) -> bool:
    """
    Valida si un valor corresponde a un RUC natural ecuatoriano.

    La validación confirma que el identificador:
    - tenga 13 dígitos,
    - termine en 001,
    - y que sus primeros 10 dígitos formen una cédula válida.

    Args:
        value (str): RUC natural a evaluar.

    Returns:
        bool: True si el valor cumple la estructura esperada.
    """
    if not _is_digits(value, 13):
        return False

    value = str(value).strip()
    return value.endswith("001") and validate_ec_cedula(value[:10])


def validate_ec_ruc_empresa(value: str) -> bool:
    """
    Valida si un valor corresponde a un RUC de empresa ecuatoriana.

    La validación actual comprueba la estructura básica:
    - 13 dígitos,
    - tercer dígito igual a 6 o 9,
    - y sufijo final 001.

    Args:
        value (str): RUC de empresa a evaluar.

    Returns:
        bool: True si el valor cumple la estructura esperada.
    """
    if not _is_digits(value, 13):
        return False

    value = str(value).strip()
    third_digit = int(value[2])
    return third_digit in {6, 9} and value.endswith("001")
