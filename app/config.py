from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass
class Settings:
    project_name: str
    threshold: float
    sample_size: int
    seed_secret: str
    input_path: str
    output_path: str
    log_path: str
    sensitive_types: list[str]
    tables: list[str]


def load_settings(config_file: str = "config/settings.yaml") -> Settings:
    """
    Load application settings from a YAML file.
    """
    config_path = Path(config_file)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_file}")

    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    return Settings(
        project_name=data["project_name"],
        threshold=data["threshold"],
        sample_size=data["sample_size"],
        seed_secret=data["seed_secret"],
        input_path=data["input_path"],
        output_path=data["output_path"],
        log_path=data["log_path"],
        sensitive_types=data["sensitive_types"],
        tables=data["tables"],
    )