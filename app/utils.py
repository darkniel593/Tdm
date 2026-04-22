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