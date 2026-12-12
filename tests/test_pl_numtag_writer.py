"""Polish numbers are spoken by numtag."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender

FEMININE = GrammaticalGender.FEMININE
NEUTRAL = GrammaticalGender.NEUTRAL


class TestPolishNumtagWriter(unittest.TestCase):

    def test_whole_numbers(self):
        self.assertEqual(pronounce_number(21, "pl"), "dwadzieścia jeden")
        self.assertEqual(pronounce_number(2, "pl", gender=FEMININE), "dwie")
        self.assertEqual(pronounce_number(1, "pl", gender=NEUTRAL), "jedno")
        self.assertEqual(pronounce_number(2000, "pl"), "dwa tysiące")
        self.assertEqual(pronounce_number(-5, "pl"), "minus pięć")

    def test_ordinals(self):
        self.assertEqual(pronounce_ordinal(21, "pl"), "dwudziesty pierwszy")
        self.assertEqual(pronounce_ordinal(21, "pl", gender=FEMININE), "dwudziesta pierwsza")
        self.assertEqual(pronounce_ordinal(1000, "pl"), "tysięczny")

    def test_decimals_and_scientific(self):
        self.assertEqual(pronounce_number(3.14, "pl"), "trzy przecinek jeden cztery")
        self.assertEqual(pronounce_number(2000, "pl", scientific=True),
                         "dwa razy dziesięć do potęgi trzy")

    def test_fraction(self):
        self.assertEqual(pronounce_fraction("3/4", "pl"), "trzy czwarte")

    def test_past_the_numtag_maximum_reads_scientifically(self):
        self.assertEqual(pronounce_number(10 ** 300, "pl"),
                         "jeden razy dziesięć do potęgi trzysta")


if __name__ == "__main__":
    unittest.main()
