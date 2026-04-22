"""
Módulo encargado de escanear archivos y evaluar las columnas para detectar datos sensibles.

Utiliza funciones de detección provistas en el módulo `detectors` aplicadas de manera 
vectorizada o iterativa sobre conjuntos de datos utilizando la librería `pandas`.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.detectors import (
    is_email,
    is_ec_phone,
    validate_ec_cedula,
    validate_ec_ruc_empresa,
    validate_ec_ruc_natural,
)


DETECTOR_MAP = {
    "cedula_ec": validate_ec_cedula,
    "ruc_natural": validate_ec_ruc_natural,
    "ruc_empresa": validate_ec_ruc_empresa,
    "telefono_ec": is_ec_phone,
    "email": is_email,
}


def score_column(series: pd.Series, active_types: list[str]) -> dict[str, float]:
    """
    Evalúa una Serie de pandas aplicando los detectores de datos sensibles disponibles.

    Por cada fila válida y no nula en la columna, se verifica si cumple con los criterios
    de datos sensibles (como cédula, email o teléfono). Retorna las probabilidades
    relativas de cada tipo sensible, calculadas dividiendo los aciertos por el total 
    de registros analizados.

    Args:
        series (pd.Series): La columna de un dataframe de pandas a evaluar.

    Returns:
        dict[str, float]: Diccionario con el tipo de dato como llave y el coeficiente de
            probabilidad correspondiente (entre 0.0 y 1.0).
    """
    non_null_values = series.dropna().astype(str).str.strip()
    sample_values = non_null_values
    total = len(sample_values)

    if total == 0:
        return {data_type: 0.0 for data_type in active_types}

    scores: dict[str, float] = {}

    for data_type in active_types:
        detector = DETECTOR_MAP[data_type]
        hits = sum(detector(v) for v in sample_values)
        scores[data_type] = hits / total

    return scores


def scan_file(file_path: str, sample_size: int, sensitive_types: list[str]) -> list[dict]:
    """
    Escanea todas las columnas de un archivo CSV para detectar el posible tipo 
    de información sensible que contengan y evalúa cuál tiene mayor coincidencia.

    El archivo se lee con pd.read_csv preservando valores vacíos como strings 
    y desactivando la inferencia de NAs. Si ninguna coincidencia es encontrada
    (un puntaje máximo de 0), el tipo detectado será 'unknown'.

    Args:
        file_path (str): Ruta completa o relativa al archivo CSV que se desea inspeccionar.

    Returns:
        list[dict]: Retorna una lista de diccionarios, un diccionario por cada columna, 
            indicando el nombre de la tabla, nombre de la columna, el tipo detectado
            (detected_type) con mayor congruencia y su puntaje consolidado (score).
    """
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    active_types = [t for t in sensitive_types if t in DETECTOR_MAP]
    if not active_types:
        active_types = list(DETECTOR_MAP)

    results = []

    for column in df.columns:
        series = df[column].dropna().astype(str).str.strip()
        if sample_size and sample_size > 0 and len(series) > sample_size:
            series = series.sample(n=sample_size, random_state=42)

        scores = score_column(series, active_types)
        if not scores:
            scores = {data_type: 0.0 for data_type in active_types}

        best_type = max(scores, key=scores.get) if scores else "unknown"
        best_score = scores[best_type] if scores else 0.0

        if best_score == 0:
            best_type = "unknown"

        results.append(
            {
                "table": Path(file_path).name,
                "column": column,
                "detected_type": best_type,
                "score": round(best_score, 4),
            }
        )

    return results
