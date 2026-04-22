import unittest

from app.detectors import (
    is_ec_phone,
    validate_ec_cedula,
    validate_ec_ruc_empresa,
    validate_ec_ruc_natural,
)
from app.utils import generate_valid_ec_cedula, generate_valid_ec_ruc_natural


class DetectorTests(unittest.TestCase):
    def test_valid_cedula_is_accepted(self) -> None:
        cedula = generate_valid_ec_cedula(17)
        self.assertTrue(validate_ec_cedula(cedula))

    def test_valid_ruc_natural_is_accepted(self) -> None:
        ruc = generate_valid_ec_ruc_natural(17)
        self.assertTrue(validate_ec_ruc_natural(ruc))

    def test_structural_ruc_empresa_is_accepted(self) -> None:
        ruc = "1791234567001"
        self.assertTrue(validate_ec_ruc_empresa(ruc))

    def test_phone_is_accepted(self) -> None:
        self.assertTrue(is_ec_phone("0912345678"))


if __name__ == "__main__":
    unittest.main()
