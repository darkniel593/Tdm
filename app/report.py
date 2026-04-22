"""
Módulo responsable de la generación de reportes.

Proporciona las funcionalidades necesarias para transformar los resultados del escaneo
de datos a formatos de reporte legibles y estructurados, como archivos CSV.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd


def save_scan_report(results: list[dict], output_file: str) -> None:
    """
    Guarda los resultados del escaneo de sensibilidad en un archivo de texto plano (CSV).

    Asegura además que el directorio destino exista previo a la creación del archivo.

    Args:
        results (list[dict]): Lista de diccionarios con el detalle del escaneo 
            por cada columna y tabla.
        output_file (str): Ruta completa al archivo CSV de reporte de salida.
    """
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False, encoding="utf-8")

def save_transformation_audit(results: list[dict], output_file: str) -> None:
    """
    Guarda un registro detallado (auditoría) de las transformaciones realizadas en un archivo CSV.

    Este reporte permite trazar qué tablas y columnas fueron procesadas durante la 
    fase de anonimización.

    Args:
        results (list[dict]): Lista de diccionarios con el detalle de la auditoría.
        output_file (str): Ruta completa al archivo CSV donde se guardará el reporte.
    """
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False, encoding="utf-8")