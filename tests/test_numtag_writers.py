"""The Indonesian writer speaks through numtag, and falls back to its own code where numtag refuses.

Each expected value is typed by hand from the Indonesian numeral rules.
"""
import unittest
from decimal import Decimal
from unittest.mock import patch

from ovos_number_parser import numbers_id, pronounce_number, pronounce_ordinal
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

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(ValueError):
            pronounce_ordinal(2.5, "id")

    def test_the_old_code_answers_where_numtag_refuses(self):
        with patch.object(numbers_id, "spell_number", return_value=None):
            self.assertEqual(numbers_id.pronounce_number_id(1234), "seribu dua ratus tiga puluh empat")
            self.assertEqual(numbers_id.pronounce_ordinal_id(3), "ketiga")


if __name__ == "__main__":
    unittest.main()
