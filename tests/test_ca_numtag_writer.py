"""Catalan numbers are spoken by numtag; the feminine takes "una", "dues" and keeps "set"."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import DigitPronunciation, GrammaticalGender

FEMININE = GrammaticalGender.FEMININE


class TestCatalanNumtagWriter(unittest.TestCase):
    def test_feminine_cardinals(self):
        # GIEC: only "un" and "dos" inflect ("una", "dues"); "set" and "vint" do not
        for number, spoken in ((7, "set"), (20, "vint"), (21, "vint-i-una"),
                               (1001, "mil una"), (2021, "dues mil vint-i-una")):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "ca", gender=FEMININE), spoken)

    def test_masculine_cardinals(self):
        self.assertEqual(pronounce_number(21, "ca"), "vint-i-un")
        self.assertEqual(pronounce_number(2021, "ca"), "dos mil vint-i-un")

    def test_ordinals_follow_the_gender(self):
        self.assertEqual(pronounce_ordinal(10, "ca"), "desè")
        self.assertEqual(pronounce_ordinal(21, "ca", gender=FEMININE), "vint-i-unena")

    def test_decimal_digits_by_default(self):
        self.assertEqual(pronounce_number(3.14, "ca"), "tres coma un quatre")
        self.assertEqual(pronounce_number(3.14, "ca", digits=DigitPronunciation.FULL_NUMBER),
                         "tres coma catorze")

    def test_fraction(self):
        self.assertEqual(pronounce_fraction("3/4", "ca"), "tres quarts")

    def test_past_the_numtag_maximum_reads_scientifically(self):
        self.assertEqual(pronounce_number(10 ** 36, "ca"), "un per deu elevat a trenta-sis")


if __name__ == "__main__":
    unittest.main()
