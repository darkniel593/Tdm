"""
Módulo encargado de la transformación y anonimización de tablas de datos.

Este módulo aplica las reglas de anonimización basadas en los resultados del escaneo previo,
gestionando grupos de correlación para mantener la integridad referencial y generando 
automáticamente registros de auditoría detallados sobre las filas cambiadas.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.anonymizer import DeterministicAnonymizer
from app.detectors import (
    is_email,
    is_ec_phone,
    validate_ec_cedula,
    validate_ec_ruc_empresa,
    validate_ec_ruc_natural,
)


def build_column_scope_map(correlation_groups: dict[str, list[str]]) -> dict[str, str]:
    """
    Construye un mapa de nombres de columnas totalmente calificados hacia su ámbito de correlación.

    Este mapa permite identificar qué columnas deben compartir el mismo valor anonimizado 
    para el mismo dato original (ej: documento_identidad en dos tablas distintas).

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

    if validate_ec_ruc_natural(value):
        return "ruc_natural"
    if validate_ec_ruc_empresa(value):
        return "ruc_empresa"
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
) -> tuple[pd.DataFrame, list[dict]]:
    """
    Anonimiza un archivo CSV basándose en el reporte de escaneo y genera auditoría de cambios.

    Lee el archivo original, identifica las columnas sensibles y aplica la transformación.
    Diferencia entre columnas normales (basadas en umbral) y mixtas (celda por celda).
    Calcula además la cantidad de filas modificadas por cada columna procesada.

    Args:
        file_path (str): Ruta al archivo CSV original.
        scan_report (pd.DataFrame): Dataframe con los resultados del escaneo de sensibilidad.
        threshold (float): Umbral de sensibilidad para decidir si se anonimiza una columna.
        anonymizer (DeterministicAnonymizer): Instancia del anonimizador a utilizar.
        scope_map (dict[str, str]): Mapa de columnas a grupos de correlación globales.
        mixed_columns (list[str]): Listado de columnas marcadas para evaluación mixta.
        mixed_column_type_scopes (dict[str, dict[str, str]]): Configuración de ámbitos 
            específicos por tipo de dato para las columnas mixtas.

    Returns:
        tuple[pd.DataFrame, list[dict]]: Una tupla que contiene:
            - El dataframe de pandas con los datos anonimizados.
            - Una lista de diccionarios con los registros de auditoría por columna.
    """
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    original_df = df.copy()
    table_name = Path(file_path).name

    table_scan = scan_report[scan_report["table"] == table_name]
    audit_rows: list[dict] = []

    for _, row in table_scan.iterrows():
        column = row["column"]
        detected_type = row["detected_type"]
        score = float(row["score"])
        fq_column = f"{table_name}.{column}"

        if column not in df.columns:
            continue

        rows_total = len(df)
        rows_changed = 0
        scope_used = None
        strategy = None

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
            rows_changed = int((original_df[column] != df[column]).sum())
            scope_used = "mixed_by_type"
            strategy = "value_based_mixed_column"

            audit_rows.append(
                {
                    "table": table_name,
                    "column": column,
                    "detected_type": detected_type,
                    "score": score,
                    "threshold": threshold,
                    "should_anonymize": True,
                    "scope_applied": scope_used,
                    "strategy": strategy,
                    "rows_total": rows_total,
                    "rows_changed": rows_changed,
                }
            )
            continue

        if detected_type == "unknown" or score < threshold:
            audit_rows.append(
                {
                    "table": table_name,
                    "column": column,
                    "detected_type": detected_type,
                    "score": score,
                    "threshold": threshold,
                    "should_anonymize": False,
                    "scope_applied": "",
                    "strategy": "skipped",
                    "rows_total": rows_total,
                    "rows_changed": 0,
                }
            )
            continue

        scope_used = scope_map.get(fq_column, fq_column)
        strategy = "column_based_threshold"

        df[column] = df[column].apply(
            lambda v: anonymizer.anonymize_value(v, detected_type, scope_used)
        )

        rows_changed = int((original_df[column] != df[column]).sum())

        audit_rows.append(
            {
                "table": table_name,
                "column": column,
                "detected_type": detected_type,
                "score": score,
                "threshold": threshold,
                "should_anonymize": True,
                "scope_applied": scope_used,
                "strategy": strategy,
                "rows_total": rows_total,
                "rows_changed": rows_changed,
            }
        )

    return df, audit_rows 
