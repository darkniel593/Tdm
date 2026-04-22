from __future__ import annotations

import logging
from pathlib import Path
from pythonjsonlogger import jsonlogger


def setup_logger(log_path: str) -> logging.Logger:
    """
    Configure a JSON structured logger.
    """
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("tdm_logger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(log_path, encoding="utf-8")
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger