"""
Módulo para la anonimización determinística de datos sensibles.

Este módulo proporciona una clase capaz de transformar datos sensibles (cédulas, teléfonos,
correos) en valores sintéticos que mantienen el formato original y son consistentes
entre ejecuciones gracias al uso de una semilla secreta y funciones de hash.
"""
from __future__ import annotations

import hashlib
from typing import Dict

from app.detectors import (
    is_email,
    is_ec_phone,
    validate_ec_cedula,
    validate_ec_ruc_empresa,
    validate_ec_ruc_natural,
)


class DeterministicAnonymizer:
    """
    Anonimizador determinístico para identificaciones ecuatorianas, números telefónicos y correos.
    
    Attributes:
        secret (str): Semilla secreta utilizada para garantizar que la anonimización sea 
            irreversible pero repetible.
        cache (Dict[str, str]): Almacenamiento temporal de valores ya procesados para optimizar 
            el rendimiento y garantizar consistencia dentro de la misma sesión.
    """

    def __init__(self, secret: str) -> None:
        """
        Inicializa el anonimizador con una semilla secreta.

        Args:
            secret (str): Valor secreto para las funciones de derivación de hash.
        """
        self.secret = secret
        self.cache: Dict[str, str] = {}

    def _hash(self, scope: str, value: str) -> str:
        """
        Genera un hash SHA-256 basado en el secreto, el contexto (scope) y el valor.

        Args:
            scope (str): El contexto o grupo de correlación (ej: nombre de grupo).
            value (str): El valor original a procesar.

        Returns:
            str: Representación hexadecimal del hash generado.
        """
        raw = f"{self.secret}|{scope}|{value}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def anonymize_value(self, value: str, data_type: str, scope: str) -> str:
        """
        Anonimiza un valor de forma determinística basado en su tipo y contexto.

        Args:
            value (str): El valor original a anonimizar.
            data_type (str): Tipo de dato ('cedula_ec', 'telefono_ec', 'email').
            scope (str): Ámbito o contexto para mantener la integridad referencial.

        Returns:
            str: El valor anonimizado que cumple con el formato del tipo original.
        """
        if value is None:
            return value

        value = str(value).strip()
        cache_key = f"{scope}|{data_type}|{value}"

        if cache_key in self.cache:
            return self.cache[cache_key]

        if data_type == "cedula_ec":
            result = self._anonymize_cedula(value, scope)
        elif data_type == "ruc_natural":
            result = self._anonymize_ruc_natural(value, scope)
        elif data_type == "ruc_empresa":
            result = self._anonymize_ruc_empresa(value, scope)
        elif data_type == "telefono_ec":
            result = self._anonymize_phone(value, scope)
        elif data_type == "email":
            result = self._anonymize_email(value, scope)
        else:
            result = value

        self.cache[cache_key] = result
        return result

    def _anonymize_cedula(self, value: str, scope: str) -> str:
        """
        Genera una cédula ecuatoriana sintética válida basada en el hash del valor original.

        Args:
            value (str): Cédula original.
            scope (str): Contexto de anonimización.

        Returns:
            str: Cédula ecuatoriana válida generada de forma determinística.
        """
        if not validate_ec_cedula(value):
            return value

        digest = self._hash(scope, value)

        province = (int(digest[0:2], 16) % 24) + 1
        third_digit = int(digest[2], 16) % 6
        body = int(digest[3:9], 16) % 1000000
        first_nine = f"{province:02d}{third_digit}{body:06d}"

        digits = list(map(int, first_nine))
        total = 0
        for i in range(9):
            num = digits[i]
            if i % 2 == 0:
                num *= 2
                if num > 9:
                    num -= 9
            total += num

        verifier = (10 - (total % 10)) % 10
        return first_nine + str(verifier)

    def _anonymize_ruc_natural(self, value: str, scope: str) -> str:
        """
        Genera un RUC natural sintético conservando la estructura y el sufijo 001.

        Args:
            value (str): RUC natural original.
            scope (str): Contexto de anonimización.

        Returns:
            str: RUC natural sintético de 13 dígitos.
        """
        if not validate_ec_ruc_natural(value):
            return value

        base_cedula = self._anonymize_cedula(value[:10], scope)
        return f"{base_cedula}001"

    def _anonymize_ruc_empresa(self, value: str, scope: str) -> str:
        """
        Genera un RUC de empresa sintético con estructura estable y determinística.

        Args:
            value (str): RUC de empresa original.
            scope (str): Contexto de anonimización.

        Returns:
            str: RUC de empresa sintético de 13 dígitos.
        """
        if not validate_ec_ruc_empresa(value):
            return value

        digest = self._hash(scope, value)
        province = (int(digest[0:2], 16) % 24) + 1
        third_digit = 6 if int(digest[2], 16) % 2 == 0 else 9
        body = int(digest[3:10], 16) % 10_000_000
        first_ten = f"{province:02d}{third_digit}{body:07d}"
        return f"{first_ten}001"

    def _anonymize_phone(self, value: str, scope: str) -> str:
        """
        Genera un número de teléfono ecuatoriano sintético (09XXXXXXXX).

        Args:
            value (str): Teléfono original.
            scope (str): Contexto de anonimización.

        Returns:
            str: Teléfono anonimizado con formato 09 + 8 dígitos derivados del hash.
        """
        if not is_ec_phone(value):
            return value

        digest = self._hash(scope, value)
        suffix_digits = "".join(str(int(ch, 16) % 10) for ch in digest[:8])
        return "09" + suffix_digits

    def _anonymize_email(self, value: str, scope: str) -> str:
        """
        Genera un correo electrónico sintético determinístico.

        Args:
            value (str): Correo original.
            scope (str): Contexto de anonimización.

        Returns:
            str: Correo anonimizado en formato 'user_hash@example.test'.
        """
        if not is_email(value):
            return value

        digest = self._hash(scope, value)
        local_part = f"user_{digest[:10]}"
        return f"{local_part}@example.test"
