import unittest
from decimal import Decimal

from stahl.preis import materialpreis_eur


class PreisTest(unittest.TestCase):
    def test_kaufmaennisch_gerundet(self):
        self.assertEqual(materialpreis_eur(7.85, "1.85"), Decimal("14.52"))

    def test_negativ_ungueltig(self):
        with self.assertRaises(ValueError):
            materialpreis_eur(-1, "1.00")


if __name__ == "__main__":
    unittest.main()
