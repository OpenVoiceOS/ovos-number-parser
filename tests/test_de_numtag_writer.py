"""German numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestGermanNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_de")

    def test_decimal_has_no_padding_zeros(self):
        # a decimal reads the digits it has: "0,5" is "null Komma fünf"
        self.assertEqual(pronounce_number(0.5, "de"), "null Komma fünf")
        self.assertEqual(pronounce_number(3.14, "de"), "drei Komma eins vier")
        self.assertEqual(pronounce_number(-2.5, "de"), "minus zwei Komma fünf")

    def test_decimal_one_is_eins(self):
        self.assertEqual(pronounce_number(0.1, "de"), "null Komma eins")

    def test_the_default_gender_is_the_counting_form(self):
        self.assertEqual(pronounce_number(1, "de"), "eins")
        self.assertEqual(pronounce_number(101, "de"), "einhunderteins")
        self.assertEqual(pronounce_number(1, "de", gender=GrammaticalGender.FEMININE), "eine")
        self.assertEqual(pronounce_number(1, "de", gender=GrammaticalGender.NEUTRAL), "ein")

    def test_ordinals_flag_reads_the_ordinal(self):
        self.assertEqual(pronounce_number(3, "de", ordinals=True), "dritte")
        self.assertEqual(pronounce_number(21, "de", ordinals=True), "einundzwanzigste")
        self.assertEqual(pronounce_number(0, "de", ordinals=True), "nullte")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "de")

    def test_fractions(self):
        self.assertEqual(pronounce_fraction("1/2", "de"), "ein halb")
        self.assertEqual(pronounce_fraction("3/4", "de"), "drei Viertel")

    def test_a_count_before_millions_stays_ein(self):
        # Duden, Richtiges und gutes Deutsch, "ein - Zahlwort": "ein" stays uninflected before a
        # plural noun ("mit hundert(und)ein Salutschüssen")
        self.assertEqual(pronounce_number(201000000, "de"), "zweihundertein Millionen")


if __name__ == "__main__":
    unittest.main()
