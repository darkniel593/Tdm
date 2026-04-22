"""
Módulo responsable de la generación de reportes y auditorías.

Proporciona las funcionalidades necesarias para exportar los resultados del escaneo,
los registros de transformación y las métricas de ejecución en formatos estructurados
como CSV y JSON.
"""
from __future__ import annotations

from pathlib import Path
import json
import pandas as pd


def save_scan_report(results: list[dict], output_file: str) -> None:
    """
    Guarda los resultados del escaneo de sensibilidad en un archivo CSV.

    Args:
        results (list[dict]): Lista de diccionarios con los puntajes de sensibilidad por columna.
        output_file (str): Ruta al archivo CSV de salida.
    """
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False, encoding="utf-8")


def save_transformation_audit(results: list[dict], output_file: str) -> None:
    """
    Guarda el registro detallado de auditoría de las transformaciones en un archivo CSV.

    Args:
        results (list[dict]): Lista de diccionarios con el detalle de cambios por columna.
        output_file (str): Ruta al archivo CSV de auditoría.
    """
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False, encoding="utf-8")


def save_execution_metrics(metrics: dict, output_file: str) -> None:
    """
    Guarda las métricas de ejecución globales en un archivo JSON.

    Args:
        metrics (dict): Diccionario con estadísticas agregadas de la ejecución.
        output_file (str): Ruta al archivo JSON de salida.
    """
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)