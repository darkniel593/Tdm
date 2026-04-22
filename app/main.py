"""
Punto de entrada principal de la aplicación.

Este módulo orquesta la herramienta de Test Data Management (TDM) inicializando
la configuración, ejecutando el escaneo de datos sensibles sobre las tablas especificadas
y generando un reporte final en formato CSV.
"""
from __future__ import annotations

from pathlib import Path

from app.config import load_settings
from app.scanner import scan_file
from app.report import save_scan_report
from app.utils import setup_logger


def main() -> None:
    """
    Función de ejecución principal de la aplicación.

    Flujo de ejecución:
    1. Carga la configuración desde el archivo `settings.yaml`.
    2. Inicializa el logger estructurado en la ruta especificada.
    3. Itera sobre cada tabla/archivo a procesar desde el directorio de entrada.
    4. Ejecuta el escáner sobre cada archivo para detectar porcentajes de sensibilidad.
    5. Agrega una bandera a cada resultado indicando si excede el umbral y requiere anonimizar.
    6. Guarda un reporte consolidado en el directorio de salida.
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

    logger.info(f"Reporte de escaneo generado satisfactoriamente: {output_report}")
    print(f"Escaneo completado. El reporte fue guardado en: {output_report}")


if __name__ == "__main__":
    main()