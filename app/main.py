from __future__ import annotations

from pathlib import Path

from app.config import load_settings
from app.scanner import scan_file
from app.report import save_scan_report
from app.utils import setup_logger


def main() -> None:
    settings = load_settings()
    logger = setup_logger(settings.log_path)

    all_results: list[dict] = []

    for table_file in settings.tables:
        file_path = Path(settings.input_path) / table_file

        if not file_path.exists():
            logger.error(f"Input file not found: {file_path}")
            continue

        logger.info(f"Scanning file: {file_path}")
        scan_results = scan_file(str(file_path))

        for row in scan_results:
            row["threshold"] = settings.threshold
            row["should_anonymize"] = row["score"] >= settings.threshold

        all_results.extend(scan_results)

    output_report = Path(settings.output_path) / "scan_report.csv"
    save_scan_report(all_results, str(output_report))

    logger.info(f"Scan report generated: {output_report}")
    print(f"Scan completed. Report saved at: {output_report}")


if __name__ == "__main__":
    main()