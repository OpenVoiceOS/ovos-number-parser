import unittest

from ovos_number_parser import pronounce_fraction


class TestBgImproperHalf(unittest.TestCase):
    def test_mixed_reading(self):
        for fraction, spoken in (("3/2", "една и половина"),
                                 ("5/2", "две и половина"),
                                 ("11/2", "пет и половина")):
            self.assertEqual(pronounce_fraction(fraction, "bg"), spoken)


if __name__ == "__main__":
    unittest.main()
