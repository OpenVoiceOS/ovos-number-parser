import re
import unittest

import pytest

from ovos_number_parser import extract_number, pronounce_number, pronounce_ordinal


class TestFaNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/828")
    def test_ordinal_of_ten_to_the_15_does_not_raise(self):
        self.assertIsInstance(pronounce_ordinal(10 ** 15, "fa"), str)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/828")
    def test_ordinal_below_ten_to_the_18_reads_back(self):
        from ovos_number_parser import is_ordinal
        self.assertEqual(is_ordinal(pronounce_ordinal(10 ** 15 + 1, "fa"), "fa"), 10 ** 15 + 1)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/829")
    def test_float_smaller_than_1e_11_has_no_run_of_zero_words(self):
        self.assertLess(pronounce_number(1.5e-25, "fa").count("صفر"), 5)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/830")
    def test_ordinal_of_ten_to_the_6_counts_the_million(self):
        # the former writer said «یک میلیونم»; numtag#830 asks for a source
        self.assertIn("یک", pronounce_ordinal(10 ** 6, "fa").split())


class TestFaRefusedOrdinals(unittest.TestCase):
    """numtag writes no ordinal of a fraction and none below 0."""

    def test_fractional_and_negative_ordinals_raise(self):
        for number in (0.5, 3.14, 1e-10, -1, -22):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "fa")


class TestFaWritesWithNumtag(unittest.TestCase):
    def test_ordinal_of_zero_and_round_thousands(self):
        # «دو هزارم» reads as 2/1000 (numtag#776), so «دو هزارمین» is first
        self.assertEqual(pronounce_ordinal(0, "fa"), "صفرمین")
        self.assertEqual(pronounce_ordinal(2000, "fa"), "دو هزارمین")

    def test_ordinal_below_ten_to_the_15(self):
        spoken = pronounce_ordinal(10 ** 15 - 1, "fa")
        self.assertIsNone(re.search(r"\d", spoken))
        self.assertTrue(spoken.startswith("نهصد و نود و نه هزار میلیارد"), spoken)

    def test_ordinal_with_a_minus_flag(self):
        self.assertEqual(pronounce_number(-2, "fa", ordinals=True), "منفی دوم")

    def test_scale_words_from_ten_to_the_12(self):
        self.assertEqual(pronounce_number(10 ** 12, "fa"), "یک هزار میلیارد")

    def test_large_cardinals_read_back(self):
        for number in (10 ** 15 + 1, 10 ** 16 + 7, 10 ** 18 - 1):
            with self.subTest(number=number):
                self.assertEqual(extract_number(pronounce_number(number, "fa"), "fa"), number)

    def test_scientific_form(self):
        self.assertEqual(pronounce_number(1500000, "fa", scientific=True),
                         "یک ممیز پنج ضربدر ده به توان شش")


if __name__ == "__main__":
    unittest.main()
