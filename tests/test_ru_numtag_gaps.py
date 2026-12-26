import unittest

import numtag
import pytest

from ovos_number_parser import (extract_number, is_ordinal, pronounce_fraction,
                                pronounce_number, pronounce_ordinal)


class TestRuNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/848")
    def test_decimal_with_a_thousands_word_reads_back(self):
        spoken = pronounce_number(3.8685, "ru", places=4)
        self.assertEqual(extract_number(spoken, "ru"), 3.8685)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/849")
    def test_dative_decimal_reads_back_as_one_decimal(self):
        spoken = numtag.spell("0.1", "ru", case="dative", gender="masculine")[0].text
        self.assertEqual([m.value for m in numtag.tag_numbers(spoken, "ru")], ["0.1"])


class TestRuWritesWithNumtag(unittest.TestCase):
    def test_ordinals_to_ten_to_the_18_read_back(self):
        for number in (10 ** 15, 10 ** 16 + 7, 10 ** 18 - 1):
            with self.subTest(number=number):
                self.assertEqual(extract_number(pronounce_number(number, "ru"), "ru"), number)
                self.assertEqual(extract_number(pronounce_ordinal(number, "ru"), "ru", ordinals=True), number)
                self.assertTrue(is_ordinal(pronounce_ordinal(number, "ru"), "ru"))

    def test_ordinal_from_ten_to_the_18_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(10 ** 18, "ru")

    def test_long_scale_trillion_and_one_thousand(self):
        self.assertEqual(pronounce_number(10 ** 12, "ru"), "триллион")
        self.assertEqual(pronounce_number(89001997, "ru"),
                         "восемьдесят девять миллионов одна тысяча девятьсот девяносто семь")

    def test_decimals_and_halves(self):
        self.assertEqual(pronounce_number(0.5, "ru"), "ноль целых пять десятых")
        self.assertEqual(pronounce_fraction("1/2", "ru"), "одна вторая")
        self.assertEqual(pronounce_fraction("3/2", "ru"), "полтора")
        self.assertEqual(pronounce_fraction("2/3", "ru"), "две трети")

    def test_improper_fractions_read_back(self):
        for numerator, denominator in ((21, 2), (20, 3), (10, 7), (31, 22), (101, 25)):
            with self.subTest(fraction=f"{numerator}/{denominator}"):
                spoken = pronounce_fraction(f"{numerator}/{denominator}", "ru")
                self.assertAlmostEqual(extract_number(spoken, "ru"), numerator / denominator, delta=0.0005)
