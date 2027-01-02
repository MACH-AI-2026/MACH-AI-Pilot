import unittest
from decimal import Decimal

from stahl.werkstoffe import bekannte_werkstoffe, dichte_kg_pro_dm3


class WerkstoffeTest(unittest.TestCase):
    def test_jeder_werkstoff_als_decimal(self):
        erwartet = {
            "S235": "7.85",
            "S355": "7.85",
            "1.4301": "7.90",
            "1.4571": "8.00",
            "AlMg3": "2.66",
        }
        for name, dichte in erwartet.items():
            with self.subTest(werkstoff=name):
                ergebnis = dichte_kg_pro_dm3(name)
                self.assertIsInstance(ergebnis, Decimal)
                self.assertEqual(ergebnis, Decimal(dichte))

    def test_gross_und_kleinschreibung_egal(self):
        for name in ("s235", "ALMG3", "almg3", "aLmG3"):
            with self.subTest(werkstoff=name):
                self.assertEqual(dichte_kg_pro_dm3(name), dichte_kg_pro_dm3(name.upper()))
        self.assertEqual(dichte_kg_pro_dm3("ALMG3"), Decimal("2.66"))

    def test_unbekannt(self):
        for name in ("S999", "Holz", "S235 ", None, 235):
            with self.subTest(werkstoff=name), self.assertRaisesRegex(ValueError, "Unbekannter Werkstoff"):
                dichte_kg_pro_dm3(name)

    def test_leer(self):
        with self.assertRaises(ValueError):
            dichte_kg_pro_dm3("")

    def test_sortierte_liste(self):
        self.assertEqual(bekannte_werkstoffe(), ["1.4301", "1.4571", "AlMg3", "S235", "S355"])

    def test_liste_ist_eine_kopie(self):
        bekannte_werkstoffe().clear()
        self.assertEqual(len(bekannte_werkstoffe()), 5)


if __name__ == "__main__":
    unittest.main()
