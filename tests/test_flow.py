import csv
import os
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch
import textwrap

import pandas as pd

from app.config import Settings
from app.main import main as run_main
from app.scanner import scan_file
from app.transform import anonymize_table, build_column_scope_map
from app.anonymizer import DeterministicAnonymizer
from app.config import load_settings


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


class FlowTests(unittest.TestCase):
    def test_scan_file_uses_sample_size(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "sample.csv"
            rows = [
                {"correo": f"user{i}@example.com", "telefono": "0912345678"}
                for i in range(10)
            ]
            _write_csv(csv_path, rows)

            original_sample = pd.Series.sample
            observed_lengths: list[int] = []

            def tracking_sample(self, n=None, *args, **kwargs):
                observed_lengths.append(len(self))
                return original_sample(self, n=n, *args, **kwargs)

            with patch("app.scanner.pd.Series.sample", new=tracking_sample):
                results = scan_file(
                    file_path=str(csv_path),
                    sample_size=3,
                    sensitive_types=["email", "telefono_ec"],
                )

            self.assertTrue(observed_lengths)
            self.assertEqual(observed_lengths[0], 10)
            self.assertEqual(results[0]["detected_type"], "email")
            self.assertEqual(results[0]["score"], 1.0)

    def test_load_settings_resolves_config_file_environment(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "custom-settings.yaml"
            config_path.write_text(
                textwrap.dedent(
                    """
                    project_name: "custom_project"
                    threshold: 0.88
                    sample_size: 12
                    seed_secret: "custom_secret"
                    input_path: "data/custom-input"
                    output_path: "data/custom-output"
                    log_path: "logs/custom.log"
                    sensitive_types:
                      - cedula_ec
                      - email
                    tables:
                      - clientes.csv
                    correlation_groups: {}
                    mixed_columns: []
                    mixed_column_type_scopes: {}
                    """
                ).strip(),
                encoding="utf-8",
            )

            with patch.dict(os.environ, {"TDM_CONFIG_FILE": str(config_path)}, clear=False):
                settings = load_settings()

            self.assertEqual(settings.project_name, "custom_project")
            self.assertEqual(settings.threshold, 0.88)
            self.assertEqual(settings.sample_size, 12)
            self.assertEqual(settings.input_path, "data/custom-input")

    def test_load_settings_resolves_prod_environment(self) -> None:
        with patch.dict(os.environ, {"TDM_ENV": "prod"}, clear=False):
            settings = load_settings()

        self.assertEqual(settings.output_path, "data/output/prod")
        self.assertEqual(settings.log_path, "logs/tdm-prod.log")

    def test_load_settings_defaults_to_dev_environment(self) -> None:
        with patch.dict(os.environ, {"TDM_ENV": ""}, clear=False):
            settings = load_settings()

        self.assertEqual(settings.output_path, "data/output")
        self.assertEqual(settings.log_path, "logs/tdm.log")

    def test_anonymize_table_preserves_correlation_and_mixed_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            clientes_path = tmp_path / "clientes.csv"
            facturas_path = tmp_path / "facturas.csv"
            notificaciones_path = tmp_path / "notificaciones.csv"

            cedula = "1710034065"
            telefono = "0912345678"
            email = "ana.perez@example.com"

            _write_csv(
                clientes_path,
                [
                    {
                        "customer_id": "CUS001",
                        "documento_identidad": cedula,
                        "telefono": telefono,
                        "email": email,
                    }
                ],
            )
            _write_csv(
                facturas_path,
                [
                    {
                        "invoice_id": "FAC001",
                        "documento_identidad": cedula,
                    }
                ],
            )
            _write_csv(
                notificaciones_path,
                [
                    {
                        "notification_id": "NOT001",
                        "destino": email,
                    },
                    {
                        "notification_id": "NOT002",
                        "destino": telefono,
                    },
                ],
            )

            scan_report = pd.DataFrame(
                [
                    {
                        "table": "clientes.csv",
                        "column": "documento_identidad",
                        "detected_type": "cedula_ec",
                        "score": 1.0,
                    },
                    {
                        "table": "facturas.csv",
                        "column": "documento_identidad",
                        "detected_type": "cedula_ec",
                        "score": 1.0,
                    },
                    {
                        "table": "clientes.csv",
                        "column": "telefono",
                        "detected_type": "telefono_ec",
                        "score": 1.0,
                    },
                    {
                        "table": "clientes.csv",
                        "column": "email",
                        "detected_type": "email",
                        "score": 1.0,
                    },
                    {
                        "table": "notificaciones.csv",
                        "column": "destino",
                        "detected_type": "email",
                        "score": 0.5,
                    },
                ]
            )
            scope_map = build_column_scope_map(
                {
                    "documento_group": [
                        "clientes.csv.documento_identidad",
                        "facturas.csv.documento_identidad",
                    ],
                    "telefono_group": ["clientes.csv.telefono"],
                    "email_group": ["clientes.csv.email"],
                }
            )
            anonymizer = DeterministicAnonymizer("secret")

            anon_clientes, _ = anonymize_table(
                file_path=str(clientes_path),
                scan_report=scan_report,
                threshold=0.9,
                anonymizer=anonymizer,
                scope_map=scope_map,
                mixed_columns=["notificaciones.csv.destino"],
                mixed_column_type_scopes={
                    "notificaciones.csv.destino": {
                        "email": "email_group",
                        "telefono_ec": "telefono_group",
                    }
                },
            )
            anon_facturas, _ = anonymize_table(
                file_path=str(facturas_path),
                scan_report=scan_report,
                threshold=0.9,
                anonymizer=anonymizer,
                scope_map=scope_map,
                mixed_columns=["notificaciones.csv.destino"],
                mixed_column_type_scopes={
                    "notificaciones.csv.destino": {
                        "email": "email_group",
                        "telefono_ec": "telefono_group",
                    }
                },
            )
            anon_notificaciones, _ = anonymize_table(
                file_path=str(notificaciones_path),
                scan_report=scan_report,
                threshold=0.9,
                anonymizer=anonymizer,
                scope_map=scope_map,
                mixed_columns=["notificaciones.csv.destino"],
                mixed_column_type_scopes={
                    "notificaciones.csv.destino": {
                        "email": "email_group",
                        "telefono_ec": "telefono_group",
                    }
                },
            )

            self.assertEqual(
                anon_clientes["documento_identidad"][0],
                anon_facturas["documento_identidad"][0],
            )
            self.assertTrue(anon_notificaciones["destino"][0].endswith("@example.test"))
            self.assertTrue(anon_notificaciones["destino"][1].startswith("09"))

    def test_main_generates_expected_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            input_dir = base / "input"
            output_dir = base / "output"
            log_dir = base / "logs"
            input_dir.mkdir()

            _write_csv(
                input_dir / "clientes.csv",
                [
                    {
                        "customer_id": "CUS001",
                        "documento_identidad": "1710034065",
                        "telefono": "0912345678",
                        "email": "ana.perez@example.com",
                    }
                ],
            )
            _write_csv(
                input_dir / "facturas.csv",
                [
                    {
                        "invoice_id": "FAC001",
                        "documento_identidad": "1710034065",
                    }
                ],
            )
            _write_csv(
                input_dir / "notificaciones.csv",
                [
                    {
                        "notification_id": "NOT001",
                        "destino": "ana.perez@example.com",
                    }
                ],
            )

            settings = Settings(
                project_name="tdm_anonymization",
                threshold=0.9,
                sample_size=2,
                seed_secret="secret",
                input_path=str(input_dir),
                output_path=str(output_dir),
                log_path=str(log_dir / "tdm.log"),
                sensitive_types=["cedula_ec", "email", "telefono_ec"],
                tables=[
                    "clientes.csv",
                    "facturas.csv",
                    "notificaciones.csv",
                ],
                correlation_groups={
                    "documento_group": [
                        "clientes.csv.documento_identidad",
                        "facturas.csv.documento_identidad",
                    ]
                },
                mixed_columns=[
                    "clientes.csv.documento_identidad",
                    "facturas.csv.documento_identidad",
                    "notificaciones.csv.destino",
                ],
                mixed_column_type_scopes={
                    "clientes.csv.documento_identidad": {
                        "cedula_ec": "documento_group",
                        "ruc_natural": "documento_group",
                        "ruc_empresa": "documento_group",
                    },
                    "facturas.csv.documento_identidad": {
                        "cedula_ec": "documento_group",
                        "ruc_natural": "documento_group",
                        "ruc_empresa": "documento_group",
                    },
                    "notificaciones.csv.destino": {
                        "email": "email_group",
                        "telefono_ec": "telefono_group",
                    }
                },
            )

            dummy_logger = types.SimpleNamespace(info=lambda *args, **kwargs: None, error=lambda *args, **kwargs: None)

            with patch("app.main.load_settings", return_value=settings), patch(
                "app.main.setup_logger", return_value=dummy_logger
            ):
                run_main()

            self.assertTrue((output_dir / "scan_report.csv").exists())
            self.assertTrue((output_dir / "transformation_audit.csv").exists())
            self.assertTrue((output_dir / "execution_metrics.json").exists())
            self.assertTrue((output_dir / "anon_clientes.csv").exists())
            self.assertTrue((output_dir / "anon_facturas.csv").exists())
            self.assertTrue((output_dir / "anon_notificaciones.csv").exists())


if __name__ == "__main__":
    unittest.main()
