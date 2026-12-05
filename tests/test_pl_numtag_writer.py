"""pronounce_number_pl speaks a whole number through numtag and a decimal
or a scientific form through its own code; both give the same words."""
import unittest

from ovos_number_parser.numbers_pl import pronounce_number_pl, pronounce_ordinal_pl
from ovos_number_parser.util import GrammaticalGender


class TestPolishWriter(unittest.TestCase):

    def test_whole_numbers(self):
        self.assertEqual(pronounce_number_pl(21), "dwadzieścia jeden")
        self.assertEqual(pronounce_number_pl(2, gender=GrammaticalGender.FEMININE), "dwie")
        self.assertEqual(pronounce_number_pl(1, gender=GrammaticalGender.NEUTRAL), "jedno")
        self.assertEqual(pronounce_number_pl(2000), "dwa tysiące")
        self.assertEqual(pronounce_number_pl(-5), "minus pięć")

    def test_ordinals(self):
        self.assertEqual(pronounce_ordinal_pl(21), "dwudziesty pierwszy")
        self.assertEqual(pronounce_ordinal_pl(21, GrammaticalGender.FEMININE), "dwudziesta pierwsza")
        self.assertEqual(pronounce_ordinal_pl(1000), "tysięczny")

    def test_decimals_and_scientific_keep_their_form(self):
        self.assertEqual(pronounce_number_pl(3.14), "trzy przecinek jeden cztery")
        self.assertEqual(pronounce_number_pl(2.567, places=2), "dwa przecinek pięć sześć")
        self.assertEqual(pronounce_number_pl(2000, scientific=True),
                         "dwa razy dziesięć do potęgi trzy")


if __name__ == "__main__":
    unittest.main()
