import re
import unittest

import pytest

from ovos_number_parser import (extract_number, is_ordinal, pronounce_fraction,
                                pronounce_number, pronounce_ordinal)


class TestHeNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/835")
    def test_scientific_flag_reads_the_exponent(self):
        self.assertIn("כפול עשר בחזקת", pronounce_number(1500000.0, "he", scientific=True))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/835")
    def test_small_value_reads_the_exponent_with_the_flag(self):
        self.assertIn("מינוס", pronounce_number(0.00015, "he", scientific=True).split("בחזקת")[-1])

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/782")
    def test_the_second_with_its_article_is_an_ordinal(self):
        self.assertTrue(is_ordinal("השני", "he"))


class TestHeWritesWithNumtag(unittest.TestCase):
    def test_scale_words(self):
        # the Academy short scale: 10**12 is «טריליון», 10**15 is «קוודריליון»
        self.assertEqual(pronounce_number(10 ** 12, "he"), "טריליון")
        self.assertEqual(pronounce_number(10 ** 15, "he"), "קוודריליון")

    def test_cardinals_and_ordinals_to_ten_to_the_18_read_back(self):
        for number in (10 ** 15 + 1, 10 ** 16 + 7, 10 ** 18 - 1):
            with self.subTest(number=number):
                spoken = pronounce_number(number, "he")
                self.assertIsNone(re.search(r"\d", spoken))
                self.assertEqual(extract_number(spoken, "he"), number)
                ordinal = pronounce_ordinal(number, "he")
                self.assertEqual(extract_number(ordinal, "he", ordinals=True), number)

    def test_ordinal_from_ten_to_the_18_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(10 ** 18, "he")

    def test_ordinals_from_11_take_the_article(self):
        self.assertEqual(pronounce_ordinal(11, "he"), "האחד עשר")
        self.assertEqual(pronounce_ordinal(1000, "he"), "האלף")

    def test_ordinal_of_zero_and_negative_ordinal_flag(self):
        self.assertEqual(pronounce_ordinal(0, "he"), "מספר אפס")
        self.assertEqual(pronounce_number(-1, "he", ordinals=True), "מינוס ראשונה")

    def test_fractional_ordinals_raise(self):
        for number in (0.5, 3.14, 1e-10, 1.999999995):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "he")

    def test_negative_ordinal_reads_the_minus_word_and_the_ordinal(self):
        self.assertEqual(pronounce_ordinal(-1, "he"), "מינוס ראשון")
        self.assertEqual(pronounce_ordinal(-22, "he"), "מינוס עשרים ושניים")

    def test_fractions(self):
        self.assertEqual(pronounce_fraction("2/9", "he"), "שתי תשיעיות")
        self.assertEqual(pronounce_fraction("11/3", "he"), "שלוש ושני שלישים")
        self.assertEqual(pronounce_fraction("1/11", "he"), "אחת חלקי אחת עשרה")
        self.assertEqual(pronounce_fraction("23/2", "he"), "אחת עשרה וחצי")


class TestFractionsNumtagRefuses(unittest.TestCase):
    """numtag refuses some fractions; onp reads the value, never a wrong one."""

    def assertReadsBack(self, fraction, lang):
        numerator, denominator = map(int, fraction.split("/"))
        spoken = pronounce_fraction(fraction, lang)
        self.assertAlmostEqual(extract_number(spoken, lang), numerator / denominator, delta=0.0005)

    def test_he_fractions_with_a_two_digit_numerator_over_3_and_4(self):
        for fraction in ("32/3", "42/4", "43/4", "332/3", "442/4", "443/4"):
            with self.subTest(fraction=fraction):
                self.assertReadsBack(fraction, "he")

    def test_a_large_numerator_keeps_its_digits(self):
        # the reader returns a float, so the words are compared with the integer reading
        whole = pronounce_number(41152263004115226, "fy")
        self.assertEqual(pronounce_fraction("123456789012345679/3", "fy"), whole + " komma trije trije trije")
        self.assertEqual(pronounce_fraction("-123456789012345679/3", "fy"),
                         "min " + whole + " komma trije trije trije")

    def test_a_remainder_that_rounds_up_carries_into_the_whole_part(self):
        # 1999.9997 rounds to 2000.000: no decimal tail, and the whole part is 2000
        self.assertEqual(pronounce_fraction("19999997/10000", "sk"), pronounce_number(2000, "sk"))

    def test_persian_keeps_cardinal_and_ordinal_from_a_denominator_of_11(self):
        self.assertEqual(pronounce_fraction("1/11", "fa"), "یک یازدهم")

    def test_he_large_odd_halves_keep_their_value(self):
        for fraction, value in (("2001/2", 1000.5), ("10001/2", 5000.5),
                                ("-2001/2", -1000.5), ("1000000000001/2", 500000000000.5)):
            with self.subTest(fraction=fraction):
                spoken = pronounce_fraction(fraction, "he")
                self.assertTrue(spoken.endswith("נקודה חמש"))
                self.assertEqual(extract_number(spoken, "he"), value)

    def test_he_half_above_float_precision_keeps_its_digits(self):
        spoken = pronounce_fraction("123456789012345679/2", "he")
        self.assertEqual(extract_number(spoken, "he"), 61728394506172839.5)

    def test_halves_and_fractions_of_other_numtag_languages_read_back(self):
        for lang in ("sk", "et", "fi", "hu"):
            for fraction in ("3/2", "4/2", "2001/2", "101/2", "7/22", "1/21"):
                with self.subTest(lang=lang, fraction=fraction):
                    self.assertReadsBack(fraction, lang)

    def test_a_fraction_past_the_maximum_or_below_three_decimals_raises(self):
        for lang in ("sk", "fi"):
            for fraction in ("10000000000000000001/2", "1/3000"):
                with self.subTest(lang=lang, fraction=fraction), \
                        self.assertRaises(NotImplementedError):
                    pronounce_fraction(fraction, lang)


class TestFractionWordsThatReadBackWrong(unittest.TestCase):
    """numtag writes these fractions, and its own words read back as another value."""

    def assertReadsBack(self, fraction, lang):
        numerator, denominator = map(int, fraction.split("/"))
        spoken = pronounce_fraction(fraction, lang)
        self.assertAlmostEqual(extract_number(spoken, lang), numerator / denominator, delta=0.0005)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/836")
    def test_sl_2001_over_2(self):
        self.assertReadsBack("2001/2", "sl")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/837")
    def test_pt_3_over_2(self):
        self.assertReadsBack("3/2", "pt")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/838")
    def test_tr_2001_over_2(self):
        self.assertReadsBack("2001/2", "tr")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/839")
    def test_id_and_ms_2001_over_2(self):
        self.assertReadsBack("2001/2", "id")
        self.assertReadsBack("2001/2", "ms")


class TestFractionGapsOfPersianAndUkrainian(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/841")
    def test_fa_numtag_spells_one_eleventh(self):
        import numtag
        self.assertEqual(numtag.spell("1/11", "fa")[0].text, "یک یازدهم")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/842")
    def test_uk_decimal_with_a_zero_whole_part_reads_back(self):
        self.assertAlmostEqual(extract_number("нуль кома нуль чотири вісім", "uk"), 0.048, delta=0.0005)


class TestFractionWordsTheReaderTakesForOrdinals(unittest.TestCase):
    """A count plus an ordinal reads as a compound ordinal, not as a fraction."""

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/843")
    def test_bg_10_over_3(self):
        self.assertAlmostEqual(extract_number(pronounce_fraction("10/3", "bg"), "bg"), 10 / 3, delta=0.0005)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/844")
    def test_uk_10_over_2(self):
        self.assertAlmostEqual(extract_number(pronounce_fraction("10/2", "uk"), "uk"), 5, delta=0.0005)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/845")
    def test_fa_100_over_2(self):
        self.assertAlmostEqual(extract_number(pronounce_fraction("100/2", "fa"), "fa"), 50, delta=0.0005)


class TestFyNumtagWritesAndRefuses(unittest.TestCase):
    def test_scale_words_hundred_and_thousand_are_bare(self):
        self.assertEqual(pronounce_number(100, "fy"), "hûndert")
        self.assertEqual(pronounce_number(1000, "fy"), "tûzen")
        self.assertEqual(pronounce_number(10 ** 6, "fy"), "ien miljoen")

    def test_ordinal_of_zero_and_101(self):
        self.assertEqual(pronounce_ordinal(0, "fy"), "nulde")
        self.assertEqual(pronounce_ordinal(101, "fy"), "hûndertearste")

    def test_odd_halves(self):
        self.assertEqual(pronounce_fraction("3/2", "fy"), "oardel")
        self.assertEqual(pronounce_fraction("5/2", "fy"), "twa en in heal")

    def test_even_half_and_a_large_numerator_read_the_value(self):
        self.assertEqual(pronounce_fraction("4/2", "fy"), "twa")
        self.assertEqual(pronounce_fraction("20/3", "fy"), "seis komma seis seis sân")

    def test_to_ten_to_the_18_read_back(self):
        for number in (10 ** 15 + 1, 10 ** 16 + 7, 10 ** 18 - 1):
            with self.subTest(number=number):
                self.assertEqual(extract_number(pronounce_number(number, "fy"), "fy"), number)
                self.assertEqual(extract_number(pronounce_ordinal(number, "fy"), "fy", ordinals=True), number)

    def test_from_ten_to_the_18_raises(self):
        for function in (pronounce_number, pronounce_ordinal):
            with self.subTest(function=function.__name__), self.assertRaises(NotImplementedError):
                function(10 ** 18, "fy")

    def test_negative_and_fractional_ordinals_raise(self):
        for number in (-1, -22, 0.5, 1e-10):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "fy")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/796")
    def test_round_numerator_before_a_part_word_is_a_fraction(self):
        self.assertAlmostEqual(extract_number("tweintich tredde", "fy"), 20 / 3, delta=0.0005)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/797")
    def test_nul_before_a_part_word_is_a_fraction(self):
        self.assertFalse(is_ordinal("nul fyfte", "fy"))
