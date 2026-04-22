"""
Punto de entrada principal de la aplicación de Test Data Management (TDM).

Este módulo orquesta el flujo completo de la herramienta:
1. Inicialización de cronómetro y configuración.
2. Escaneo de archivos para detección de datos sensibles y recolección de estadísticas iniciales.
3. Ejecución de la fase de anonimización determinística y auditoría de cambios.
4. Generación de métricas finales de ejecución y reportes en CSV y JSON.
"""
from __future__ import annotations

from pathlib import Path
import time
import pandas as pd

from app.anonymizer import DeterministicAnonymizer
from app.config import load_settings
from app.report import (
    save_execution_metrics,
    save_scan_report,
    save_transformation_audit,
)
from app.scanner import scan_file
from app.transform import anonymize_table, build_column_scope_map
from app.utils import setup_logger


def main() -> None:
    """
    Ejecuta el flujo completo de escaneo, anonimización y recolección de métricas.

    El proceso incluye:
    - Seguimiento del tiempo de ejecución (latencia).
    - Escaneo de todas las tablas configuradas para identificar columnas sensibles.
    - Anonimización de datos aplicando estrategias basadas en umbral o por valor (mixtas).
    - Consolidación de un registro de auditoría con el conteo de filas modificadas.
    - Exportación de métricas globales de rendimiento y resultados en formato JSON.
    """
    start_time = time.perf_counter()

    settings = load_settings()
    logger = setup_logger(settings.log_path)

    all_scan_results: list[dict] = []
    all_audit_rows: list[dict] = []

    total_tables_processed = 0
    total_columns_scanned = 0
    total_sensitive_columns_detected = 0
    total_rows_changed = 0

    # Fase 1: Escaneo de sensibilidad
    for table_file in settings.tables:
        file_path = Path(settings.input_path) / table_file

        if not file_path.exists():
            logger.error(f"Archivo de entrada no encontrado: {file_path}")
            continue

        logger.info(f"Escaneando archivo: {file_path}")
        scan_results = scan_file(
            file_path=str(file_path),
            sample_size=settings.sample_size,
            sensitive_types=settings.sensitive_types,
        )

        for row in scan_results:
            row["threshold"] = settings.threshold
            fq_column = f"{row['table']}.{row['column']}"
            row["should_anonymize"] = (
                row["score"] >= settings.threshold
                or fq_column in settings.mixed_columns
            )

            if row["detected_type"] != "unknown" and row["should_anonymize"]:
                total_sensitive_columns_detected += 1

        total_tables_processed += 1
        total_columns_scanned += len(scan_results)
        all_scan_results.extend(scan_results)

    output_report = Path(settings.output_path) / "scan_report.csv"
    save_scan_report(all_scan_results, str(output_report))
    logger.info(f"Reporte de escaneo generado: {output_report}")

    scan_report_df = pd.DataFrame(all_scan_results)
    anonymizer = DeterministicAnonymizer(settings.seed_secret)
    scope_map = build_column_scope_map(settings.correlation_groups)

    # Fase 2: Anonimización y Auditoría
    for table_file in settings.tables:
        input_file = Path(settings.input_path) / table_file
        output_file = Path(settings.output_path) / f"anon_{table_file}"

        if not input_file.exists():
            continue

        logger.info(f"Anonimizando archivo: {input_file}")
        anon_df, audit_rows = anonymize_table(
            file_path=str(input_file),
            scan_report=scan_report_df,
            threshold=settings.threshold,
            anonymizer=anonymizer,
            scope_map=scope_map,
            mixed_columns=settings.mixed_columns,
            mixed_column_type_scopes=settings.mixed_column_type_scopes,
        )

        anon_df.to_csv(output_file, index=False, encoding="utf-8")
        logger.info(f"Archivo anonimizado generado: {output_file}")

        all_audit_rows.extend(audit_rows)
        total_rows_changed += sum(int(row["rows_changed"]) for row in audit_rows)

    audit_file = Path(settings.output_path) / "transformation_audit.csv"
    save_transformation_audit(all_audit_rows, str(audit_file))
    logger.info(f"Auditoría de transformación generada: {audit_file}")

    elapsed_seconds = round(time.perf_counter() - start_time, 4)

    # Consolidación de métricas de ejecución
    metrics = {
        "project_name": settings.project_name,
        "tables_configured": len(settings.tables),
        "tables_processed": total_tables_processed,
        "columns_scanned": total_columns_scanned,
        "sensitive_columns_detected": total_sensitive_columns_detected,
        "rows_changed_total": total_rows_changed,
        "threshold": settings.threshold,
        "execution_time_seconds": elapsed_seconds,
        "output_files": {
            "scan_report": str(output_report),
            "transformation_audit": str(audit_file),
        },
    }

    metrics_file = Path(settings.output_path) / "execution_metrics.json"
    save_execution_metrics(metrics, str(metrics_file))
    logger.info(f"Métricas de ejecución generadas: {metrics_file}")

    print("Escaneo y anonimización completados con éxito.")
    print(f"Tiempo de ejecución: {elapsed_seconds} segundos")
    print(f"Archivo de métricas: {metrics_file}")


if __name__ == "__main__":
    main()
