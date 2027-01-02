import unittest

from stahl.hohlprofil import rechteckrohr_kg


class RechteckrohrTest(unittest.TestCase):
    def test_normalfall(self):
        # 60*40 - 54*34 = 564 mm²; x 2000 mm x 7,85e-6 kg/mm³ = 8,8548 kg
        self.assertEqual(rechteckrohr_kg(60, 40, 3, 2000), 8.855)

    def test_quadratrohr(self):
        # 40*40 - 34*34 = 444 mm²; x 1000 mm x 7,85e-6 kg/mm³ = 3,4854 kg
        self.assertEqual(rechteckrohr_kg(40, 40, 3, 1000), 3.485)

    def test_kaufmaennisch_gerundet(self):
        # 10*10 - 8*8 = 36 mm²; x 1250 mm x 7,85e-6 kg/mm³ = 0,35325 kg
        # x 10 = 3,5325 kg -> genau halb, wird aufgerundet
        self.assertEqual(rechteckrohr_kg(10, 10, 1, 12500), 3.533)

    def test_wand_zu_dick(self):
        for masse in ((40, 40, 20, 1000), (60, 40, 20, 1000), (40, 60, 25, 1000)):
            with self.subTest(masse=masse), self.assertRaises(ValueError):
                rechteckrohr_kg(*masse)

    def test_null_und_negativ_sind_ungueltig(self):
        for stelle in range(4):
            for wert in (0, -1, float("nan"), float("inf")):
                masse = [60, 40, 3, 1000]
                masse[stelle] = wert
                with self.subTest(masse=masse), self.assertRaises(ValueError):
                    rechteckrohr_kg(*masse)

    def test_zu_grosse_masse(self):
        with self.assertRaises(ValueError):
            rechteckrohr_kg(60, 40, 3, 1e40)


if __name__ == "__main__":
    unittest.main()
