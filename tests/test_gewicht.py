import unittest

from stahl.gewicht import flachstahl_kg


class FlachstahlTest(unittest.TestCase):
    def test_bekannter_wert(self):
        # 100 x 10 x 1000 mm = 1 dm³ ... 0,785 dm³ -> 7,85 kg
        self.assertEqual(flachstahl_kg(100, 10, 1000), 7.85)

    def test_null_ist_ungueltig(self):
        with self.assertRaises(ValueError):
            flachstahl_kg(0, 10, 1000)


if __name__ == "__main__":
    unittest.main()
