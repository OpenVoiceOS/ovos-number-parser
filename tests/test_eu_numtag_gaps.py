import unittest

import pytest

from ovos_number_parser import (extract_number, pronounce_fraction,
                                pronounce_number, pronounce_ordinal)
from ovos_number_parser.util import GrammaticalGender


class TestEuNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/864")
    def test_a_count_before_a_part_word_of_13_to_19_reads_back(self):
        spoken = pronounce_fraction("2/13", "eu")
        self.assertAlmostEqual(extract_number(spoken, "eu"), 2 / 13, delta=0.0005)


class TestEuWritesWithNumtag(unittest.TestCase):
    def test_a_decimal_reads_the_digits_as_a_number(self):
        self.assertEqual(pronounce_number(3.14, "eu"), "hiru koma hamalau")
        self.assertEqual(extract_number("hiru koma hamalau", "eu"), 3.14)

    def test_the_first_ordinal_is_lehen(self):
        self.assertEqual(pronounce_ordinal(1, "eu"), "lehen")
        self.assertEqual(pronounce_ordinal(0, "eu"), "zerogarren")

    def test_a_negative_ordinal_has_no_spoken_form(self):
        with self.assertRaisesRegex(NotImplementedError, "has no spoken ordinal for -1"):
            pronounce_ordinal(-1, "eu")

    def test_every_negative_ordinal_flag_reads_back(self):
        for number in range(-1000, 0):
            for gender in GrammaticalGender:
                spoken = pronounce_number(number, "eu", ordinals=True, gender=gender)
                self.assertEqual(extract_number(spoken, "eu", ordinals=True), number, spoken)

    def test_the_default_gender_is_the_same_for_every_gender(self):
        for gender in GrammaticalGender:
            self.assertEqual(pronounce_number(21, "eu", gender=gender), pronounce_number(21, "eu"))

    def test_a_cardinal_from_ten_to_the_24_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_number(10 ** 24, "eu")


if __name__ == "__main__":
    unittest.main()
