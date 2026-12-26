"""Indonesian and Malay speak through numtag.

Each expected value is typed by hand from the Indonesian numeral rules.
"""
import unittest
from decimal import Decimal

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.numtag_writers import spell_number
from ovos_number_parser.util import DigitPronunciation, GrammaticalGender, Scale


class TestSpellNumber(unittest.TestCase):

    def test_cardinal(self):
        self.assertEqual(spell_number(0, "id"), "nol")
        self.assertEqual(spell_number(100, "id"), "seratus")
        self.assertEqual(spell_number(1234567, "id"),
                         "satu juta dua ratus tiga puluh empat ribu lima ratus enam puluh tujuh")

    def test_negative(self):
        self.assertEqual(spell_number(-12, "id"), "minus dua belas")

    def test_decimal_reads_each_digit_by_default(self):
        self.assertEqual(spell_number(3.14, "id"), "tiga koma satu empat")

    def test_decimal_reads_as_a_number_when_asked(self):
        self.assertEqual(spell_number(3.14, "id", digits=DigitPronunciation.FULL_NUMBER),
                         "tiga koma empat belas")
        self.assertEqual(spell_number(Decimal("2.25"), "id", digits=DigitPronunciation.FULL_NUMBER),
                         "dua koma dua puluh lima")

    def test_places(self):
        self.assertEqual(spell_number(3.14, "id", places=1), "tiga koma satu")

    def test_ordinal(self):
        self.assertEqual(spell_number(1, "id", ordinal=True), "pertama")
        self.assertEqual(spell_number(21, "id", ordinal=True), "kedua puluh satu")

    def test_gender_and_scale_do_not_change_indonesian(self):
        self.assertEqual(spell_number(5, "id", gender=GrammaticalGender.NEUTRAL, scale=Scale.LONG), "lima")

    def test_numtag_refusal_returns_none(self):
        self.assertIsNone(spell_number(-3, "id", ordinal=True))
        self.assertIsNone(spell_number(2.5, "id", ordinal=True))


class TestIndonesianRoutedThroughNumtag(unittest.TestCase):

    def test_pronounce_number(self):
        self.assertEqual(pronounce_number(1234567, "id"),
                         "satu juta dua ratus tiga puluh empat ribu lima ratus enam puluh tujuh")
        self.assertEqual(pronounce_number(-12, "id"), "minus dua belas")

    def test_decimal_default_is_digit_by_digit(self):
        self.assertEqual(pronounce_number(3.14, "id"), "tiga koma satu empat")

    def test_digits_number_reads_the_decimals_as_one_number(self):
        self.assertEqual(pronounce_number(2.25, "id", digits=DigitPronunciation.FULL_NUMBER),
                         "dua koma dua puluh lima")
        self.assertEqual(pronounce_number(1234.5678, "id", digits=DigitPronunciation.FULL_NUMBER),
                         "seribu dua ratus tiga puluh empat koma lima ratus enam puluh delapan")

    def test_scientific(self):
        self.assertEqual(pronounce_number(123456789, "id", scientific=True),
                         "satu koma dua tiga lima kali sepuluh pangkat delapan")

    def test_a_value_past_the_tables_reads_its_mantissa_digit_by_digit(self):
        self.assertEqual(pronounce_number(Decimal("1.235e5000"), "id"),
                         "satu koma dua tiga lima kali sepuluh pangkat lima ribu")

    def test_ordinal(self):
        self.assertEqual(pronounce_ordinal(2, "id"), "kedua")
        self.assertEqual(pronounce_ordinal(1, "id"), "pertama")

    def test_a_value_past_the_numtag_maximum_reads_in_scientific_form(self):
        self.assertEqual(pronounce_number(10 ** 18, "id"), "satu kali sepuluh pangkat delapan belas")

    def test_ordinal_of_a_fraction_has_no_reading(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(2.5, "id")

    def test_ordinal_below_one_has_no_reading(self):
        for number in (0, -3):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "id")


class TestMalay(unittest.TestCase):
    """The decimal word is "perpuluhan": numtag lexicon ms.json, CLDR 48 RBNF (ICU 78) ms
    %spellout-cardinal "x.x: << perpuluhan >>;" and Kamus Dewan Edisi Keempat, "perpuluhan"."""

    def test_cardinal(self):
        self.assertEqual(pronounce_number(0, "ms"), "sifar")
        self.assertEqual(pronounce_number(8, "ms"), "lapan")
        self.assertEqual(pronounce_number(10 ** 9, "ms"), "satu bilion")

    def test_decimal_reads_digit_by_digit(self):
        self.assertEqual(pronounce_number(3.14, "ms"), "tiga perpuluhan satu empat")

    def test_ordinal(self):
        self.assertEqual(pronounce_ordinal(1, "ms"), "pertama")
        self.assertEqual(pronounce_ordinal(8, "ms"), "kelapan")

    def test_ordinal_below_one_has_no_reading(self):
        for number in (0, -3):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "ms")


if __name__ == "__main__":
    unittest.main()
