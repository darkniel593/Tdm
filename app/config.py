"""
Módulo para la carga y gestión de la configuración del proyecto.

Este módulo define la estructura de la configuración a través de una clase de datos
y proporciona la funcionalidad para cargar los valores desde un archivo YAML,
incluyendo mapeos avanzados para correlación de datos y alcances específicos por tipo 
en columnas mixtas.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass
class Settings:
    """
    Representa la configuración global de la aplicación.
    
    Attributes:
        project_name (str): El nombre del proyecto.
        threshold (float): Umbral mínimo de coincidencia para considerar un dato como sensible.
        sample_size (int): Tamaño de la muestra a evaluar (en caso de utilizar muestreo).
        seed_secret (str): Semilla secreta utilizada para procesos de anonimización.
        input_path (str): Ruta del directorio de los archivos de entrada.
        output_path (str): Ruta del directorio donde se guardarán los resultados.
        log_path (str): Ruta del archivo donde se guardarán los registros (logs).
        sensitive_types (list[str]): Lista de tipos de datos sensibles a detectar.
        tables (list[str]): Lista de archivos (tablas) a analizar.
        correlation_groups (dict[str, list[str]]): Grupos de columnas que deben mantener 
            correlación durante la anonimización.
        mixed_columns (list[str]): Lista de columnas que contienen tipos de datos mixtos.
        mixed_column_type_scopes (dict[str, dict[str, str]]): Mapeo detallado para columnas mixtas 
            que define qué ámbito (scope) usar según el tipo de dato detectado en la celda.
    """
    project_name: str
    threshold: float
    sample_size: int
    seed_secret: str
    input_path: str
    output_path: str
    log_path: str
    sensitive_types: list[str]
    tables: list[str]
    correlation_groups: dict[str, list[str]]
    mixed_columns: list[str]
    mixed_column_type_scopes: dict[str, dict[str, str]]


def load_settings(config_file: str = "config/settings.yaml") -> Settings:
    """
    Carga la configuración de la aplicación desde un archivo YAML.

    Args:
        config_file (str, optional): Ruta relativa o absoluta al archivo YAML de 
            configuración. Por defecto es "config/settings.yaml".

    Returns:
        Settings: Una instancia de la clase Settings poblada con los datos del archivo.

    Raises:
        FileNotFoundError: Si el archivo de configuración especificado no existe.
    """
    config_path = Path(config_file)
    if not config_path.exists():
        raise FileNotFoundError(f"Archivo de configuración no encontrado: {config_file}")

    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    return Settings(
        project_name=data["project_name"],
        threshold=data["threshold"],
        sample_size=data["sample_size"],
        seed_secret=data["seed_secret"],
        input_path=data["input_path"],
        output_path=data["output_path"],
        log_path=data["log_path"],
        sensitive_types=data["sensitive_types"],
        tables=data["tables"],
        correlation_groups=data.get("correlation_groups", {}),
        mixed_columns=data.get("mixed_columns", []),
        mixed_column_type_scopes=data.get("mixed_column_type_scopes", {}),
    )