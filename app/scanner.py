"""
Módulo encargado de escanear archivos y evaluar las columnas para detectar datos sensibles.

Utiliza funciones de detección provistas en el módulo `detectors` aplicadas de manera 
vectorizada o iterativa sobre conjuntos de datos utilizando la librería `pandas`.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

from app.detectors import is_email, is_ec_phone, validate_ec_cedula


def score_column(series: pd.Series) -> dict[str, float]:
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
    non_null_values = (
        series.dropna()
        .astype(str)
        .str.strip()
    )

    total = len(non_null_values)

    if total == 0:
        return {
            "cedula_ec": 0.0,
            "email": 0.0,
            "telefono_ec": 0.0,
        }

    cedula_hits = sum(validate_ec_cedula(v) for v in non_null_values)
    email_hits = sum(is_email(v) for v in non_null_values)
    phone_hits = sum(is_ec_phone(v) for v in non_null_values)

    return {
        "cedula_ec": cedula_hits / total,
        "email": email_hits / total,
        "telefono_ec": phone_hits / total,
    }


def scan_file(file_path: str) -> list[dict]:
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
    results = []

    for column in df.columns:
        scores = score_column(df[column])

        # Determinar el tipo de dato que tuvo mayor coincidencia
        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]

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