"""Dutch numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestDutchNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_nl")

    def test_decimal_has_no_padding_zeros(self):
        # Inburgering.org (a learner site), "Prijzen, decimalen en hoeveelheden": "0,5 is nul komma vijf",
        # "3,5 is drie komma vijf"; e-ANS 7.1.1.1.2 reads a decimal with "komma" ("Twee komma drie miljoen")
        self.assertEqual(pronounce_number(0.5, "nl"), "nul komma vijf")
        self.assertEqual(pronounce_number(3.5, "nl"), "drie komma vijf")
        self.assertEqual(pronounce_number(-2.25, "nl"), "min twee komma twee vijf")

    def test_ordinals_flag_reads_the_ordinal(self):
        # e-ANS 7.2.1: één - eerste, drie - derde, acht - achtste
        self.assertEqual(pronounce_number(1, "nl", ordinals=True), "eerste")
        self.assertEqual(pronounce_number(3, "nl", ordinals=True), "derde")
        self.assertEqual(pronounce_number(21, "nl", ordinals=True), "eenentwintigste")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "nl")

    def test_gender_does_not_change_a_dutch_numeral(self):
        for gender in GrammaticalGender:
            with self.subTest(gender=gender):
                self.assertEqual(pronounce_number(21, "nl", gender=gender), "eenentwintig")
                self.assertEqual(pronounce_ordinal(3, "nl", gender=gender), "derde")

    def test_fractions(self):
        # e-ANS 7.3: "een half", "twee derde (2/3)"
        self.assertEqual(pronounce_fraction("1/2", "nl"), "een half")
        self.assertEqual(pronounce_fraction("2/3", "nl"), "twee derde")

    def test_een_takes_no_accent_where_the_article_cannot_stand(self):
        # Taaladvies.net, "Eén / een van de": a stress mark goes on "een" only "als het een
        # telwoord is en het ten onrechte als lidwoord zou kunnen worden gelezen"
        self.assertEqual(pronounce_number(2001, "nl"), "tweeduizend een")
        self.assertEqual(pronounce_number(0.1, "nl"), "nul komma een")

    def test_an_ordinal_keeps_the_count_before_its_last_scale_word(self):
        # Taaladvies.net, "Aaneenschrijven van telwoorden": the ordinal is the matching cardinal
        # ("één miljard één miljoen") plus -ste, as "4 000 000e" is "vier miljoenste"
        self.assertEqual(pronounce_ordinal(1001000000, "nl"), "één miljard één miljoenste")


if __name__ == "__main__":
    unittest.main()
