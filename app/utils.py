"""
Módulo de utilidades generales para la aplicación.

Proporciona funciones complementarias que asisten con tareas comunes o de infraestructura,
como la configuración del sistema de bitácoras (logs).
"""
from __future__ import annotations

import logging
from pathlib import Path
from pythonjsonlogger import jsonlogger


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
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger

import random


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