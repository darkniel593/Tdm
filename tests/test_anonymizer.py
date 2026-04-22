import unittest

from app.anonymizer import DeterministicAnonymizer
from app.detectors import validate_ec_cedula, validate_ec_ruc_natural
from app.utils import generate_valid_ec_cedula, generate_valid_ec_ruc_natural


class AnonymizerTests(unittest.TestCase):
    def test_cedula_is_deterministic_and_valid(self) -> None:
        anonymizer = DeterministicAnonymizer("secret")
        original = generate_valid_ec_cedula(17)
        anon_1 = anonymizer.anonymize_value(original, "cedula_ec", "scope_a")
        anon_2 = anonymizer.anonymize_value(original, "cedula_ec", "scope_a")

        self.assertEqual(anon_1, anon_2)
        self.assertTrue(validate_ec_cedula(anon_1))

    def test_ruc_natural_preserves_structure(self) -> None:
        anonymizer = DeterministicAnonymizer("secret")
        original = generate_valid_ec_ruc_natural(17)
        anon = anonymizer.anonymize_value(original, "ruc_natural", "scope_b")

        self.assertEqual(len(anon), 13)
        self.assertTrue(validate_ec_ruc_natural(anon))
        self.assertTrue(anon.endswith("001"))


if __name__ == "__main__":
    unittest.main()
