import unittest
from decimal import Decimal

from stahl.winkel import winkel_kg


class WinkelTest(unittest.TestCase):
    def test_gleichschenklig(self):
        # 5 x (50 + 50 - 5) = 475 mm²; x 1000 mm x 7,85e-6 = 3,72875 kg
        self.assertEqual(winkel_kg(50, 50, 5, 1000), 3.729)

    def test_ungleichschenklig(self):
        # 10 x (100 + 50 - 10) = 1400 mm²; x 2000 mm x 7,85e-6 = 21,98 kg
        self.assertEqual(winkel_kg(100, 50, 10, 2000), 21.98)
        self.assertEqual(winkel_kg(50, 100, 10, 2000), 21.98)

    def test_kaufmaennisch_gerundet(self):
        # 2 x (100 + 100 - 2) = 396 mm²; x 125 mm x 7,85e-6 = 0,388575 kg
        self.assertEqual(winkel_kg(100, 100, 2, 125), 0.389)

    def test_decimal_und_float(self):
        self.assertEqual(winkel_kg(Decimal("50"), 50.0, Decimal("5"), 1000.0), 3.729)

    def test_dicke_zu_gross(self):
        for masse in ((50, 50, 50, 1000), (100, 50, 50, 1000), (50, 100, 60, 1000)):
            with self.subTest(masse=masse), self.assertRaisesRegex(ValueError, "Dicke"):
                winkel_kg(*masse)

    def test_null_und_negativ_sind_ungueltig(self):
        for stelle in range(4):
            for wert in (0, -1):
                masse = [50, 50, 5, 1000]
                masse[stelle] = wert
                with self.subTest(masse=masse), self.assertRaises(ValueError):
                    winkel_kg(*masse)

    def test_keine_endliche_zahl_ist_ungueltig(self):
        for wert in (float("nan"), float("inf"), "50", None, True):
            with self.subTest(wert=wert), self.assertRaises(ValueError):
                winkel_kg(50, 50, 5, wert)

    def test_uebergrosse_masse_sind_ungueltig(self):
        with self.assertRaises(ValueError):
            winkel_kg(1e300, 1e300, 5, 1e300)


if __name__ == "__main__":
    unittest.main()
