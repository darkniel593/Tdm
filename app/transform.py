"""
Módulo encargado de la transformación y anonimización de tablas de datos.

Este módulo aplica las reglas de anonimización basadas en los resultados del escaneo previo,
gestionando grupos de correlación para mantener la integridad referencial y detectando
tipos de datos en columnas mixtas de forma dinámica.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

from app.anonymizer import DeterministicAnonymizer
from app.detectors import is_email, is_ec_phone, validate_ec_cedula


def build_column_scope_map(correlation_groups: dict[str, list[str]]) -> dict[str, str]:
    """
    Construye un mapa de nombres de columnas totalmente calificados hacia su ámbito de correlación.

    Este mapa permite identificar qué columnas deben compartir el mismo valor anonimizado 
    para el mismo dato original (ej: cedula_cliente en dos tablas distintas).

    Args:
        correlation_groups (dict[str, list[str]]): Diccionario donde la llave es el nombre 
            del grupo y el valor es la lista de columnas (formato 'tabla.columna').

    Returns:
        dict[str, str]: Un mapeo de 'tabla.columna' -> 'nombre_del_grupo'.
    """
    scope_map: dict[str, str] = {}

    for scope_name, columns in correlation_groups.items():
        for col in columns:
            scope_map[col] = scope_name

    return scope_map


def detect_value_type(value: str) -> str | None:
    """
    Detecta el tipo de dato sensible para una celda individual en columnas de tipo mixto.

    Evalúa si un valor específico corresponde a una cédula, teléfono o correo electrónico.

    Args:
        value (str): El valor a inspeccionar.

    Returns:
        str | None: El nombre del tipo detectado ('cedula_ec', 'telefono_ec', 'email') 
            o None si no coincide con ningún tipo conocido.
    """
    if value is None:
        return None

    value = str(value).strip()

    if validate_ec_cedula(value):
        return "cedula_ec"
    if is_ec_phone(value):
        return "telefono_ec"
    if is_email(value):
        return "email"

    return None


def anonymize_table(
    file_path: str,
    scan_report: pd.DataFrame,
    threshold: float,
    anonymizer: DeterministicAnonymizer,
    scope_map: dict[str, str],
    mixed_columns: list[str],
    mixed_column_type_scopes: dict[str, dict[str, str]],
) -> pd.DataFrame:
    """
    Anonimiza un archivo CSV basándose en el reporte de escaneo y los ámbitos configurados.

    Lee el archivo e identifica las columnas sensibles. Las columnas marcadas como mixtas 
    se procesan celda por celda detectando su tipo y aplicando el ámbito de correlación 
    específico definido en la configuración.

    Args:
        file_path (str): Ruta al archivo CSV original.
        scan_report (pd.DataFrame): Dataframe con los resultados del escaneo de sensibilidad.
        threshold (float): Umbral de sensibilidad para decidir si se anonimiza una columna.
        anonymizer (DeterministicAnonymizer): Instancia del anonimizador a utilizar.
        scope_map (dict[str, str]): Mapa de columnas a grupos de correlación generales.
        mixed_columns (list[str]): Listado de columnas marcadas para evaluación mixta.
        mixed_column_type_scopes (dict[str, dict[str, str]]): Configuración de ámbitos 
            específicos por tipo de dato para las columnas mixtas.

    Returns:
        pd.DataFrame: Un dataframe de pandas con los datos anonimizados.
    """
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    table_name = Path(file_path).name

    table_scan = scan_report[scan_report["table"] == table_name]

    for _, row in table_scan.iterrows():
        column = row["column"]
        detected_type = row["detected_type"]
        score = float(row["score"])
        fq_column = f"{table_name}.{column}"

        if column not in df.columns:
            continue

        # Las columnas mixtas se evalúan valor por valor
        if fq_column in mixed_columns:
            type_scope_cfg = mixed_column_type_scopes.get(fq_column, {})

            def transform_mixed_value(v: str) -> str:
                value_type = detect_value_type(v)
                if value_type is None:
                    return v

                scope = type_scope_cfg.get(value_type, fq_column)
                return anonymizer.anonymize_value(v, value_type, scope)

            df[column] = df[column].apply(transform_mixed_value)
            continue

        if detected_type == "unknown" or score < threshold:
            continue

        scope = scope_map.get(fq_column, fq_column)

        df[column] = df[column].apply(
            lambda v: anonymizer.anonymize_value(v, detected_type, scope)
        )

    return df