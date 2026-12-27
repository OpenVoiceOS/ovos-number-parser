import re
import unittest

import pytest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import Scale

MULTI_WORD_DENOMINATORS = (21, 22, 24, 25, 27, 56, 99, 101, 231,
                           10 ** 4, 10 ** 5, 10 ** 7, 10 ** 8, 10 ** 10)


class TestEtNumtagGaps(unittest.TestCase):
    def test_part_word_of_several_words_is_not_an_ordinal(self):
        fallbacks = [pronounce_fraction(f"1/{d}", "et") == "üks " + pronounce_ordinal(d, "et")
                     for d in MULTI_WORD_DENOMINATORS]
        self.assertFalse(any(fallbacks), fallbacks)

    def test_even_half_is_not_an_ordinal(self):
        fallbacks = [pronounce_fraction(f"{n}/2", "et") == f"{pronounce_number(n, 'et')} {pronounce_ordinal(2, 'et')}"
                     for n in (2, 4, 200)]
        self.assertFalse(any(fallbacks), fallbacks)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/819")
    def test_cardinal_of_ten_to_the_18_is_words(self):
        self.assertIsNone(re.search(r"\d", pronounce_number(10 ** 18, "et")))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/819")
    def test_ordinal_of_ten_to_the_18_does_not_raise(self):
        self.assertIsInstance(pronounce_ordinal(10 ** 18, "et"), str)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/819")
    def test_scientific_form(self):
        self.assertNotEqual(pronounce_number(1500000, "et", scientific=True),
                            pronounce_number(1500000, "et"))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/819")
    def test_tiny_float_has_no_run_of_zero_words(self):
        self.assertLess(pronounce_number(1.5e-25, "et").count("null"), 5)


class TestEtRefusedOrdinals(unittest.TestCase):
    """numtag writes no ordinal below 0 and none of a fraction: the call raises."""

    def test_negative_and_fractional_ordinals_raise(self):
        for number in (-1, -22, 0.5, 3.14):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "et")


class TestEtOrdinalFlag(unittest.TestCase):
    """numtag and RBNF have no et ordinal for a negative or a fractional value."""

    def test_negative_whole_value_is_minus_and_the_ordinal(self):
        self.assertEqual(pronounce_number(-2, "et", ordinals=True), "miinus teine")
        self.assertEqual(pronounce_number(-21, "et", ordinals=True), "miinus kahekümne esimene")

    def test_fractional_value_reads_as_a_cardinal(self):
        self.assertEqual(pronounce_number(3.5, "et", ordinals=True), "kolm koma viis")
        self.assertEqual(pronounce_number(-3.5, "et", ordinals=True), "miinus kolm koma viis")


class TestEtWritesBelowTenToThe18(unittest.TestCase):
    def test_ordinal_zero(self):
        self.assertEqual(pronounce_ordinal(0, "et"), "nullis")

    def test_halves(self):
        self.assertEqual(pronounce_fraction("3/2", "et"), "poolteist")
        self.assertEqual(pronounce_fraction("5/2", "et"), "kaks ja pool")
        self.assertEqual(pronounce_fraction("9/2", "et"), "neli ja pool")

    def test_one_word_part_words(self):
        self.assertEqual(pronounce_fraction("1/5", "et"), "üks viiendik")
        self.assertEqual(pronounce_fraction("2/5", "et"), "kaks viiendikku")
        self.assertEqual(pronounce_fraction("1/20", "et"), "üks kahekümnendik")
        self.assertEqual(pronounce_fraction("1/1000", "et"), "üks tuhandik")

    def test_ordinal_multiplier_below_ten_stands_apart(self):
        # numtag lists «kahetuhandes» as the second variant
        self.assertEqual(pronounce_ordinal(2000, "et"), "kahe tuhandes")
        self.assertEqual(pronounce_ordinal(2 * 10 ** 6, "et"), "kahe miljones")

    def test_largest_cardinal_has_no_digit(self):
        self.assertIsNone(re.search(r"\d", pronounce_number(10 ** 18 - 1, "et")))
        # the words in full of the long scale, where 10^12 is «biljon»
        spoken = pronounce_number(10 ** 18 - 1, "et", scale=Scale.LONG)
        self.assertIsNone(re.search(r"\d", spoken))
        self.assertTrue(spoken.startswith("üheksasada üheksakümmend üheksa tuhat üheksasada üheksakümmend üheksa biljonit"), spoken)

    def test_largest_ordinal_has_no_digit(self):
        self.assertIsNone(re.search(r"\d", pronounce_ordinal(10 ** 18 - 1, "et")))


if __name__ == "__main__":
    unittest.main()
