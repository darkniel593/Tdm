"""
Módulo de utilidades generales para la aplicación.

Proporciona funciones complementarias que asisten con tareas comunes o de infraestructura,
como la configuración del sistema de bitácoras (logs).
"""
from __future__ import annotations

import logging
import random
from pathlib import Path

try:
    from pythonjsonlogger import jsonlogger
except ImportError:  # pragma: no cover - fallback de infraestructura
    jsonlogger = None


def setup_logger(log_path: str) -> logging.Logger:
    """
    Configura e inicializa un registrador (logger) con formato estructurado en JSON.

    Crea además los directorios padre del archivo de log si estos no existen.
    
    Args:
        log_path (str): Ruta completa al archivo donde se almacenará el archivo 
            de registro (log).

    Returns:
        logging.Logger: La instancia del logger configurada lista para ser utilizada.
    """
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("tdm_logger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(log_path, encoding="utf-8")
        if jsonlogger is not None:
            formatter = jsonlogger.JsonFormatter(
                "%(asctime)s %(levelname)s %(name)s %(message)s"
            )
        else:
            formatter = logging.Formatter(
                "%(asctime)s %(levelname)s %(name)s %(message)s"
            )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def _calculate_ec_cedula_verifier(first_nine: str) -> str:
    """
    Calcula el dígito verificador de una cédula ecuatoriana.

    Args:
        first_nine (str): Los primeros nueve dígitos del identificador.

    Returns:
        str: El dígito verificador calculado.
    """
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
    return str(verifier)


def generate_valid_ec_cedula(province_code: int = 17) -> str:
    """
    Genera un número de cédula ecuatoriana válido al azar.

    Utiliza el algoritmo de módulo 10 para garantizar que el último dígito 
    (dígito verificador) concuerde matemáticamente con el código de provincia 
    y el resto de dígitos generados de forma aleatoria. Especialmente útil 
    para la creación de datos de prueba.

    Args:
        province_code (int, optional): El código numérico de provincia. 
            Debe estar en el rango de 1 a 24. Por defecto es 17 (Pichincha).

    Returns:
        str: Un número de cédula en formato de cadena de texto y con 10 dígitos.

    Raises:
        ValueError: Si `province_code` es menor a 1 o mayor a 24.
    """
    if province_code < 1 or province_code > 24:
        raise ValueError("province_code must be between 1 and 24")

    third_digit = random.randint(0, 5)
    first_nine = f"{province_code:02d}{third_digit}{random.randint(0, 999999):06d}"
    verifier = _calculate_ec_cedula_verifier(first_nine)
    return first_nine + verifier


def generate_valid_ec_ruc_natural(province_code: int = 17) -> str:
    """
    Genera un RUC natural ecuatoriano válido con sufijo 001.

    Args:
        province_code (int, optional): Código de provincia para la base del RUC.

    Returns:
        str: Un RUC natural de 13 dígitos.
    """
    cedula = generate_valid_ec_cedula(province_code)
    return f"{cedula}001"


def generate_valid_ec_ruc_empresa(province_code: int = 17) -> str:
    """
    Genera un RUC de empresa ecuatoriana con formato estructural válido.

    Args:
        province_code (int, optional): Código de provincia para la base del RUC.

    Returns:
        str: Un RUC de empresa de 13 dígitos que conserva el sufijo 001.
    """
    if province_code < 1 or province_code > 24:
        raise ValueError("province_code must be between 1 and 24")

    third_digit = random.choice([6, 9])
    body = random.randint(0, 9_999_999)
    first_ten = f"{province_code:02d}{third_digit}{body:07d}"
    return f"{first_ten}001"
