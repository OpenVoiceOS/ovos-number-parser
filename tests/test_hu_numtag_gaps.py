import re
import unittest

import pytest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal


class TestHuNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/810")
    def test_cardinal_of_ten_to_the_18_is_words(self):
        self.assertIsNone(re.search(r"\d", pronounce_number(10 ** 18, "hu")))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/810")
    def test_ordinal_of_ten_to_the_18_does_not_raise(self):
        self.assertIsInstance(pronounce_ordinal(10 ** 18, "hu"), str)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/810")
    def test_decimal_with_a_denominator_of_ten_to_the_18_reads_back(self):
        from ovos_number_parser import extract_number
        spoken = pronounce_number(1e-18, "hu", places=18)
        self.assertEqual(extract_number(spoken, "hu"), 1e-18)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/811")
    def test_scientific_form(self):
        self.assertNotEqual(pronounce_number(1500000, "hu", scientific=True),
                            pronounce_number(1500000, "hu"))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/811")
    def test_scientific_fallback_has_no_english_word(self):
        self.assertNotIn("times", pronounce_number(5e-324, "hu"))


class TestHuOddHalves(unittest.TestCase):
    """An improper half reads «másfél» or «<whole> és fél»."""

    def test_odd_halves(self):
        # Beszéd és szöveg prints «kettő és fél»
        cases = {"3/2": "másfél", "5/2": "kettő és fél", "7/2": "három és fél",
                 "9/2": "négy és fél", "11/2": "öt és fél", "199/2": "kilencvenkilenc és fél",
                 "201/2": "száz és fél", "1001/2": "ötszáz és fél"}
        for fraction, expected in cases.items():
            with self.subTest(fraction=fraction):
                self.assertEqual(pronounce_fraction(fraction, "hu"), expected)


class TestHuWritesBelowTenToThe18(unittest.TestCase):
    """Values that the numtag 4.14.1a1 writer owns, spelt by hand from the digit groups."""

    def test_largest_cardinal(self):
        self.assertEqual(
            pronounce_number(10 ** 18 - 1, "hu"),
            "kilencszázkilencvenkilencbilliárd-kilencszázkilencvenkilencbillió-"
            "kilencszázkilencvenkilencmilliárd-kilencszázkilencvenkilencmillió-"
            "kilencszázkilencvenkilencezer-kilencszázkilencvenkilenc")

    def test_ordinal_zero_and_scale_words(self):
        self.assertEqual(pronounce_ordinal(0, "hu"), "nulladik")
        self.assertEqual(pronounce_ordinal(10 ** 9, "hu"), "egymilliárdodik")
        self.assertEqual(pronounce_ordinal(10 ** 12, "hu"), "egybilliomodik")
        self.assertEqual(pronounce_ordinal(10 ** 15, "hu"), "egybilliárdodik")

    def test_part_words_past_ten(self):
        self.assertEqual(pronounce_fraction("1/11", "hu"), "egy tizenegyed")
        self.assertEqual(pronounce_fraction("11/20", "hu"), "tizenegy huszad")
        self.assertEqual(pronounce_fraction("1/21", "hu"), "egy huszonegyed")

    def test_decimal_denominators_past_ten_thousandths(self):
        self.assertEqual(pronounce_number(1e-05, "hu"), "nulla egész egy százezred")
        self.assertEqual(pronounce_number(1e-10, "hu"), "nulla egész egy tízmilliárdod")
        self.assertEqual(pronounce_number(0.5, "hu", places=5), "nulla egész ötvenezer százezred")


if __name__ == "__main__":
    unittest.main()
