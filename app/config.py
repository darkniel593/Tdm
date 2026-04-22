"""
Módulo para la carga y gestión de la configuración del proyecto.

Este módulo define la estructura de la configuración a través de una clase de datos
y proporciona la funcionalidad para cargar los valores desde un archivo YAML,
incluyendo mapeos avanzados para correlación de datos y alcances específicos por tipo 
en columnas mixtas.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - fallback de infraestructura
    yaml = None


def _fallback_safe_load(raw_text: str) -> dict:
    """
    Carga una configuracion YAML simple sin depender de PyYAML.

    Args:
        raw_text (str): Contenido del archivo de configuracion.

    Returns:
        dict: Estructura de configuracion parseada.
    """
    result: dict[str, object] = {}
    current_key: str | None = None
    current_list_key: str | None = None
    current_dict_key: str | None = None

    lines = raw_text.splitlines()
    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = line.strip()

        if not stripped or stripped.startswith("#"):
            continue

        if stripped.endswith(":") and not stripped.startswith("- "):
            key = stripped[:-1].strip().strip('"')
            current_key = key
            current_list_key = None
            current_dict_key = key
            if key not in result:
                result[key] = {}
            continue

        if stripped.startswith("- "):
            value = stripped[2:].strip().strip('"')
            if current_dict_key is not None and isinstance(result.get(current_dict_key), dict):
                nested = result[current_dict_key]
                if current_list_key is None:
                    current_list_key = "__list__"
                    nested[current_list_key] = []
                nested[current_list_key].append(value)
            elif current_key is not None:
                result.setdefault(current_key, [])
                cast_list = result[current_key]
                if isinstance(cast_list, list):
                    cast_list.append(value)
            continue

        if ":" in stripped:
            key, value = stripped.split(":", 1)
            key = key.strip().strip('"')
            value = value.strip()

            if value == "":
                result[key] = {}
                current_dict_key = key
                current_list_key = None
                current_key = key
                continue

            if value.startswith('"') and value.endswith('"'):
                parsed_value: object = value[1:-1]
            elif value.lower() in {"true", "false"}:
                parsed_value = value.lower() == "true"
            elif value.replace(".", "", 1).isdigit():
                parsed_value = float(value) if "." in value else int(value)
            else:
                parsed_value = value

            if current_dict_key is not None and isinstance(result.get(current_dict_key), dict) and key != current_dict_key:
                nested = result[current_dict_key]
                nested[key] = parsed_value
            else:
                result[key] = parsed_value

    def normalize(value: object) -> object:
        if isinstance(value, dict):
            normalized: dict[str, object] = {}
            for nested_key, nested_value in value.items():
                if nested_key == "__list__":
                    return nested_value
                normalized[nested_key] = normalize(nested_value)
            return normalized
        if isinstance(value, list):
            return [normalize(item) for item in value]
        return value

    return {key: normalize(value) for key, value in result.items()}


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


def _resolve_config_path(config_file: str | None = None) -> Path:
    """
    Resuelve la ruta de configuracion segun archivo explicito o ambiente.

    Prioridad:
    1. Argumento `config_file`.
    2. Variable de entorno `TDM_CONFIG_FILE`.
    3. Variable de entorno `TDM_ENV` con valor `dev` o `prod`.
    4. Archivo base `config/settings.yaml`.

    Args:
        config_file (str | None): Ruta explicita de configuracion.

    Returns:
        Path: Ruta final del archivo de configuracion.
    """
    if config_file:
        return Path(config_file)

    env_config = os.getenv("TDM_CONFIG_FILE")
    if env_config:
        return Path(env_config)

    env_name = os.getenv("TDM_ENV", "dev").strip().lower()
    env_specific_path = Path(f"config/settings.{env_name}.yaml")
    if env_specific_path.exists():
        return env_specific_path

    return Path("config/settings.yaml")


def load_settings(config_file: str | None = None) -> Settings:
    """
    Carga la configuración de la aplicación desde un archivo YAML.

    Args:
        config_file (str | None, optional): Ruta relativa o absoluta al archivo YAML de
            configuración. Si no se provee, la selección se hace por ambiente.

    Returns:
        Settings: Una instancia de la clase Settings poblada con los datos del archivo.

    Raises:
        FileNotFoundError: Si el archivo de configuración especificado no existe.
    """
    config_path = _resolve_config_path(config_file)
    if not config_path.exists():
        raise FileNotFoundError(f"Archivo de configuración no encontrado: {config_path}")

    with config_path.open("r", encoding="utf-8") as f:
        raw_text = f.read()

    if yaml is not None:
        data = yaml.safe_load(raw_text)
    else:
        data = _fallback_safe_load(raw_text)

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
