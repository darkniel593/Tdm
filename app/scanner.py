from __future__ import annotations

from pathlib import Path
import pandas as pd

from app.detectors import is_email, is_ec_phone, validate_ec_cedula


def score_column(series: pd.Series) -> dict[str, float]:
    """
    Score a pandas Series against supported sensitive data detectors.
    Returns probabilities by sensitive type.
    """
    non_null_values = series.dropna().astype(str).str.strip()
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
    Scan all columns in a CSV file and return sensitivity scores.
    """
    df = pd.read_csv(file_path)
    results = []

    for column in df.columns:
        scores = score_column(df[column])

        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]

        results.append(
            {
                "table": Path(file_path).name,
                "column": column,
                "detected_type": best_type,
                "score": round(best_score, 4),
            }
        )

    return results