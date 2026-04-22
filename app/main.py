"""
Punto de entrada principal de la aplicación de Test Data Management (TDM).

Este módulo orquesta el flujo completo de la herramienta:
1. Carga de configuración.
2. Escaneo de archivos para detección de datos sensibles.
3. Aplicación de procesos de anonimización determinística.
4. Generación de reportes de escaneo y auditoría de transformación.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

from app.anonymizer import DeterministicAnonymizer
from app.config import load_settings
from app.report import save_scan_report, save_transformation_audit
from app.scanner import scan_file
from app.transform import anonymize_table, build_column_scope_map
from app.utils import setup_logger


def main() -> None:
    """
    Ejecuta el flujo completo de detección y anonimización de datos.

    Pasos del proceso:
    - Inicializa los ajustes y el sistema de logs.
    - Escanea los archivos CSV de entrada para identificar columnas sensibles basándose 
      en un umbral (threshold) configurado.
    - Genera un reporte detallado del escaneo.
    - Ejecuta la fase de anonimización determinística sobre las tablas, respetando 
      los grupos de correlación para mantener la integridad de los datos entre tablas.
    - Compara los datos originales contra los anonimizados para generar una auditoría 
      de filas cambiadas y guarda los archivos resultantes.
    """
    settings = load_settings()
    logger = setup_logger(settings.log_path)

    all_results: list[dict] = []

    for table_file in settings.tables:
        file_path = Path(settings.input_path) / table_file

        if not file_path.exists():
            logger.error(f"Archivo de entrada no encontrado: {file_path}")
            continue

        logger.info(f"Escaneando archivo: {file_path}")
        scan_results = scan_file(str(file_path))

        for row in scan_results:
            row["threshold"] = settings.threshold
            row["should_anonymize"] = row["score"] >= settings.threshold

        all_results.extend(scan_results)

    output_report = Path(settings.output_path) / "scan_report.csv"
    save_scan_report(all_results, str(output_report))
    logger.info(f"Reporte de escaneo generado: {output_report}")

    scan_report_df = pd.DataFrame(all_results)
    anonymizer = DeterministicAnonymizer(settings.seed_secret)
    scope_map = build_column_scope_map(settings.correlation_groups)

    audit_rows: list[dict] = []

    for table_file in settings.tables:
        input_file = Path(settings.input_path) / table_file
        output_file = Path(settings.output_path) / f"anon_{table_file}"

        if not input_file.exists():
            continue

        logger.info(f"Anonimizando archivo: {input_file}")
        anon_df = anonymize_table(
            file_path=str(input_file),
            scan_report=scan_report_df,
            threshold=settings.threshold,
            anonymizer=anonymizer,
            scope_map=scope_map,
            mixed_columns=settings.mixed_columns,
            mixed_column_type_scopes=settings.mixed_column_type_scopes,
        )

        original_df = pd.read_csv(input_file, dtype=str, keep_default_na=False)
        anon_df.to_csv(output_file, index=False, encoding="utf-8")

        for col in anon_df.columns:
            if col not in original_df.columns:
                continue

            changed = int((original_df[col] != anon_df[col]).sum())
            audit_rows.append(
                {
                    "table": table_file,
                    "column": col,
                    "changed_rows": changed,
                    "output_file": str(output_file),
                }
            )

        logger.info(f"Archivo anonimizado generado: {output_file}")

    audit_file = Path(settings.output_path) / "transformation_audit.csv"
    save_transformation_audit(audit_rows, str(audit_file))
    logger.info(f"Auditoría de transformación generada: {audit_file}")

    print("Escaneo y anonimización completados con éxito.")


if __name__ == "__main__":
    main()