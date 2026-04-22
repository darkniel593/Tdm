from __future__ import annotations

from pathlib import Path
import pandas as pd


def save_scan_report(results: list[dict], output_file: str) -> None:
    """
    Save scan results into a CSV report.
    """
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False, encoding="utf-8")