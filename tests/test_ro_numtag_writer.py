"""Romanian numbers are spoken by numtag."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestRomanianNumtagWriter(unittest.TestCase):

    def test_feminine_twelve(self):
        # DEX '09 "douăsprezece": the feminine of "doisprezece"
        self.assertEqual(pronounce_number(12, "ro", gender=GrammaticalGender.FEMININE),
                         "douăsprezece")
        self.assertEqual(pronounce_ordinal(12, "ro", gender=GrammaticalGender.FEMININE),
                         "a douăsprezecea")

    def test_feminine_units_after_a_thousand(self):
        # DEX '09 "unu" (una) and "doi" (două): the unit takes the gender after a scale word too
        feminine = GrammaticalGender.FEMININE
        self.assertEqual(pronounce_number(1001, "ro", gender=feminine), "o mie una")
        self.assertEqual(pronounce_number(1002, "ro", gender=feminine), "o mie două")

    def test_ordinal_past_a_hundred(self):
        # DEX '09 "sutălea": "între al nouăzeci și nouălea și al o sută unulea"
        self.assertEqual(pronounce_ordinal(100, "ro"), "al o sutălea")
        self.assertEqual(pronounce_ordinal(101, "ro"), "al o sută unulea")
        self.assertEqual(pronounce_ordinal(101, "ro", gender=GrammaticalGender.FEMININE),
                         "a o sută una")

    def test_neutral_ordinal_takes_the_particle(self):
        self.assertEqual(pronounce_ordinal(2, "ro", gender=GrammaticalGender.NEUTRAL), "al doilea")

    def test_decimal_reads_as_a_number(self):
        self.assertEqual(pronounce_number(3.14, "ro"), "trei virgulă paisprezece")

    def test_whole_float_reads_as_the_integer(self):
        self.assertEqual(pronounce_number(2.0, "ro"), "doi")

    def test_ordinal_numtag_refuses_raises(self):
        for value in (0, -3, 2.5):
            with self.subTest(value=value):
                with self.assertRaises(NotImplementedError):
                    pronounce_ordinal(value, "ro")

    def test_zero_denominator_raises(self):
        with self.assertRaises(ZeroDivisionError):
            pronounce_fraction("1/0", "ro")

    def test_quarter_is_a_sfert(self):
        # numtag 4.1.1a1 writes «sfert» first; «pătrime» is a variant
        self.assertEqual(pronounce_fraction("1/4", "ro"), "un sfert")
        self.assertEqual(pronounce_fraction("3/4", "ro"), "trei sferturi")

    def test_thousand_and_one_neuter(self):
        # DEX «doi»: «num. m., f. două»; a neuter noun takes the masculine singular and the feminine plural
        self.assertEqual(pronounce_number(1001, "ro", gender=GrammaticalGender.NEUTRAL), "o mie unu")
        self.assertEqual(pronounce_number(1002, "ro", gender=GrammaticalGender.NEUTRAL), "o mie două")
        self.assertEqual(pronounce_number(1002, "ro"), "o mie doi")
        self.assertEqual(pronounce_number(1001, "ro", gender=GrammaticalGender.FEMININE),
                         "o mie una")

    def test_ordinal_one_hundred_one(self):
        self.assertEqual(pronounce_ordinal(101, "ro"), "al o sută unulea")

    def test_ordinal_thousand_is_mielea(self):
        # DOOM 3 «al mielea»; numtag 4.1.0a1 wrote «al miilea»
        self.assertEqual(pronounce_ordinal(1000, "ro"), "al mielea")

    def test_numerator_of_twenty_links_with_de(self):
        self.assertEqual(pronounce_fraction("20/3", "ro"), "douăzeci de treimi")

    def test_fraction_over_one_is_a_whole_number(self):
        # numtag reads n/1 as «doi primul»
        for fraction, spoken in (("2/1", "doi"), ("7/1", "șapte")):
            with self.subTest(fraction=fraction):
                self.assertEqual(pronounce_fraction(fraction, "ro"), spoken)

    def test_a_thousand_trilioane_in_words(self):
        # DEX '09 catralion: 10 ** 24 is «un milion de trilioane»; numtag stops at 999 trilioane
        self.assertEqual(pronounce_number(10 ** 21, "ro"), "o mie de trilioane")


if __name__ == "__main__":
    unittest.main()
