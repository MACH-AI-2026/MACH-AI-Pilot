import unittest

from stahl.gewicht import flachstahl_kg, rundstahl_kg


class FlachstahlTest(unittest.TestCase):
    def test_bekannter_wert(self):
        # 100 x 10 x 1000 mm = 1 dm³ ... 0,785 dm³ -> 7,85 kg
        self.assertEqual(flachstahl_kg(100, 10, 1000), 7.85)

    def test_null_ist_ungueltig(self):
        with self.assertRaises(ValueError):
            flachstahl_kg(0, 10, 1000)


class RundstahlTest(unittest.TestCase):
    def test_bekannter_wert(self):
        # pi/4 * 20² mm² x 1000 mm x 7,85e-6 kg/mm³ = 2,466 kg
        self.assertEqual(rundstahl_kg(20, 1000), 2.466)

    def test_grenzfall_sehr_kleine_masse(self):
        # 1 x 1 mm ergibt 0,0000062 kg und wird auf 3 Stellen zu 0
        self.assertEqual(rundstahl_kg(1, 1), 0.0)

    def test_null_und_negativ_sind_ungueltig(self):
        for masse in ((0, 1000), (20, 0), (-20, 1000), (20, -1000)):
            with self.subTest(masse=masse), self.assertRaises(ValueError):
                rundstahl_kg(*masse)


if __name__ == "__main__":
    unittest.main()
