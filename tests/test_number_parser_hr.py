import unittest

import pytest

from ovos_number_parser import (extract_number, is_fractional, is_ordinal,
                                numbers_to_digits, pronounce_fraction,
                                pronounce_number, pronounce_ordinal)
from ovos_number_parser.util import GrammaticalGender

# 600 «šeststo» is the HJP headword; 1000 «tisuću» is in Školski rječnik (Matas Ivanković, p.860).
PRONOUNCE_ANCHORS = {
    0: 'nula', 1: 'jedan', 2: 'dva', 3: 'tri', 4: 'četiri', 5: 'pet',
    6: 'šest', 7: 'sedam', 8: 'osam', 9: 'devet', 10: 'deset',
    11: 'jedanaest', 12: 'dvanaest', 13: 'trinaest', 14: 'četrnaest',
    15: 'petnaest', 16: 'šesnaest', 17: 'sedamnaest', 18: 'osamnaest',
    19: 'devetnaest', 20: 'dvadeset', 21: 'dvadeset jedan', 30: 'trideset',
    42: 'četrdeset dva', 50: 'pedeset', 60: 'šezdeset', 66: 'šezdeset šest',
    70: 'sedamdeset', 80: 'osamdeset', 90: 'devedeset',
    99: 'devedeset devet', 100: 'sto', 101: 'sto jedan', 110: 'sto deset',
    123: 'sto dvadeset tri', 200: 'dvjesto', 300: 'tristo',
    400: 'četiristo', 500: 'petsto', 600: 'šeststo', 700: 'sedamsto',
    800: 'osamsto', 900: 'devetsto', 999: 'devetsto devedeset devet',
    1000: 'tisuću', 1001: 'tisuću jedan', 2000: 'dvije tisuće',
    2023: 'dvije tisuće dvadeset tri', 5000: 'pet tisuća',
    100000: 'sto tisuća',
    1000000: 'milijun', 2000000: 'dva milijuna', 5000000: 'pet milijuna',
    1000000000: 'milijarda', 2000000000: 'dvije milijarde',
}


class TestCroatianPronounce(unittest.TestCase):
    """Anchors for spoken Croatian numbers."""

    def test_pronounce_number(self):
        for number, spoken in PRONOUNCE_ANCHORS.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, lang="hr"), spoken)

    def test_pronounce_negative_and_decimal(self):
        expected = {-7: 'minus sedam', -42: 'minus četrdeset dva',
                    2.5: 'dva zarez pet', 3.14: 'tri zarez jedan četiri',
                    -3.5: 'minus tri zarez pet', 0.5: 'nula zarez pet'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, lang="hr"), spoken)


class TestCroatianExtract(unittest.TestCase):
    """Anchors for extracting numbers from Croatian text."""

    def test_extract_number(self):
        for number, spoken in PRONOUNCE_ANCHORS.items():
            with self.subTest(spoken=spoken):
                self.assertEqual(extract_number(spoken, lang="hr"), number)

    def test_extract_negative_and_decimal(self):
        expected = {-7: 'minus sedam', -42: 'minus četrdeset dva',
                    2.5: 'dva zarez pet', 3.14: 'tri zarez jedan četiri',
                    -3.5: 'minus tri zarez pet', 0.5: 'nula zarez pet'}
        for number, spoken in expected.items():
            with self.subTest(spoken=spoken):
                self.assertEqual(extract_number(spoken, lang="hr"), number)

    def test_optional_i_connector(self):
        # "dvadeset i jedan" and "dvadeset jedan" both mean 21
        self.assertEqual(extract_number("dvadeset i jedan", lang="hr"), 21)
        self.assertEqual(extract_number("dvadeset jedan", lang="hr"), 21)
        self.assertEqual(extract_number("sto dvadeset i tri", lang="hr"), 123)

    def test_feminine_and_neuter_forms(self):
        self.assertEqual(extract_number("jedna", lang="hr"), 1)
        self.assertEqual(extract_number("jedno", lang="hr"), 1)
        self.assertEqual(extract_number("dvije", lang="hr"), 2)
        self.assertEqual(extract_number("dvjesta", lang="hr"), 200)
        self.assertEqual(extract_number("šeststo", lang="hr"), 600)

    def test_decimal_markers(self):
        self.assertEqual(extract_number("pet zarez dva", lang="hr"), 5.2)
        self.assertEqual(extract_number("dvije cijele pet", lang="hr"), 2.5)

    def test_fraction_words(self):
        self.assertEqual(extract_number("pola", lang="hr"), 0.5)
        self.assertEqual(extract_number("dva i pol", lang="hr"), 2.5)
        self.assertEqual(extract_number("trećina", lang="hr"), 1 / 3)

    def test_extract_from_sentence(self):
        self.assertEqual(extract_number('imam dvadeset jedan mačku', lang="hr"),
                         21)

    def test_ordinals_flag(self):
        self.assertEqual(extract_number("prvi", lang="hr", ordinals=True), 1)
        self.assertEqual(extract_number("dvadeset prvi", lang="hr",
                                        ordinals=True), 21)

    def test_no_number(self):
        self.assertIn(extract_number("bok kako si", lang="hr"), (False, None))


class TestCroatianOrdinals(unittest.TestCase):
    def test_pronounce_ordinal(self):
        expected = {1: 'prvi', 2: 'drugi', 3: 'treći', 4: 'četvrti',
                    5: 'peti', 6: 'šesti', 7: 'sedmi', 8: 'osmi',
                    9: 'deveti', 10: 'deseti', 20: 'dvadeseti',
                    21: 'dvadeset prvi', 45: 'četrdeset peti',
                    100: 'stoti', 200: 'dvjestoti', 1000: 'tisućiti',
                    1000000: 'milijunti'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_ordinal(number, lang="hr"), spoken)

    def test_ordinal_of_zero(self):
        self.assertEqual(pronounce_ordinal(0, lang="hr"), "nulti")
        self.assertEqual(pronounce_ordinal(0, lang="hr", gender=GrammaticalGender.FEMININE), "nulta")

    def test_non_integer_ordinal_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, lang="hr")

    def test_ordinals_agree_in_gender(self):
        self.assertEqual(pronounce_ordinal(1, lang="hr", gender=GrammaticalGender.FEMININE), "prva")
        self.assertEqual(pronounce_ordinal(1, lang="hr", gender=GrammaticalGender.NEUTRAL), "prvo")

    def test_negative_ordinals_read_back(self):
        for gender in GrammaticalGender:
            for n in (-1, -21, -200, -999, -1000):
                text = pronounce_ordinal(n, lang="hr", gender=gender)
                self.assertTrue(text.startswith("minus "))
                self.assertEqual(extract_number(text, lang="hr", ordinals=True), n)

    def test_two_thousandth(self):
        # SILVER in numtag: no source for the two-word form
        self.assertEqual(pronounce_ordinal(2000, lang="hr"), "dvije tisućiti")

    def test_is_ordinal(self):
        self.assertEqual(is_ordinal("treći", lang="hr"), 3)
        self.assertEqual(is_ordinal("dvadeset prvi", lang="hr"), 21)
        self.assertFalse(is_ordinal("pas", lang="hr"))

    def test_ordinal_roundtrip_sweep(self):
        for n in list(range(1, 100)) + [100]:
            spoken = pronounce_ordinal(n, lang="hr")
            self.assertEqual(is_ordinal(spoken, lang="hr"), n,
                             f"{n}: {spoken!r}")

    def test_the_thousandth_reads_back(self):
        spoken = pronounce_ordinal(1000, lang="hr")
        self.assertEqual(is_ordinal(spoken, lang="hr"), 1000, spoken)


class TestCroatianFractions(unittest.TestCase):
    def test_pronounce_fraction(self):
        expected = {"2/3": "dvije trećine", "3/4": "tri četvrtine"}
        for frac, spoken in expected.items():
            with self.subTest(frac=frac):
                self.assertEqual(pronounce_fraction(frac, lang="hr"), spoken)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/760")
    def test_half(self):
        self.assertEqual(pronounce_fraction("1/2", lang="hr"), "polovina")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/760")
    def test_third(self):
        self.assertEqual(pronounce_fraction("1/3", lang="hr"), "trećina")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/760")
    def test_quarter(self):
        self.assertEqual(pronounce_fraction("1/4", lang="hr"), "četvrtina")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/760")
    def test_improper_half(self):
        self.assertEqual(pronounce_fraction("3/2", lang="hr"), "jedan i pol")

    def test_is_fractional(self):
        with self.subTest(case='is_fractional("polovina", lang="hr")'):
            self.assertEqual(is_fractional("polovina", lang="hr"), 0.5)
        with self.subTest(case='is_fractional("pola", lang="hr")'):
            self.assertEqual(is_fractional("pola", lang="hr"), 0.5)
        with self.subTest(case='is_fractional("trećina", lang="hr")'):
            self.assertEqual(is_fractional("trećina", lang="hr"), 1 / 3)
        with self.subTest(case='is_fractional("četvrtina", lang="hr")'):
            self.assertEqual(is_fractional("četvrtina", lang="hr"), 0.25)
        with self.subTest(case='is_fractional("petina", lang="hr")'):
            self.assertEqual(is_fractional("petina", lang="hr"), 0.2)
        with self.subTest(case='is_fractional("trećine", lang="hr")'):
            self.assertEqual(is_fractional("trećine", lang="hr"), 1 / 3)
        with self.subTest(case='is_fractional("xyzzy", lang="hr")'):
            self.assertFalse(is_fractional("xyzzy", lang="hr"))
        with self.subTest(case='is_fractional("jedan", lang="hr")'):
            self.assertFalse(is_fractional("jedan", lang="hr"))


class TestCroatianNumbersToDigits(unittest.TestCase):
    def test_in_sentence(self):
        self.assertEqual(
            numbers_to_digits("imam dvadeset jedan mačku", lang="hr"),
            "imam 21 mačku")
        self.assertEqual(
            numbers_to_digits("imam dvadeset i jedan mačku", lang="hr"),
            "imam 21 mačku")

    def test_no_numbers(self):
        self.assertEqual(numbers_to_digits("bok kako si", lang="hr").strip(),
                         "bok kako si")


class TestCroatianRoundTrip(unittest.TestCase):
    """pronounce_number output must be understood by extract_number."""

    def test_round_trip(self):
        numbers = list(range(0, 200)) + \
            [201, 222, 300, 345, 400, 456, 500, 678, 700, 891, 900, 999,
             1000, 1001, 2000, 2023, 5000, 9999, 10000, 21000, 100000,
             1000000, 2000000, 1000000000, 2000000000]
        for number in numbers:
            with self.subTest(number=number):
                spoken = pronounce_number(number, lang="hr")
                self.assertEqual(extract_number(spoken, lang="hr"), number)

    def test_round_trip_negative_and_decimal(self):
        for number in [-7, -42, 2.5, 3.14, -3.5, 0.5]:
            with self.subTest(number=number):
                spoken = pronounce_number(number, lang="hr")
                self.assertEqual(extract_number(spoken, lang="hr"), number)


if __name__ == "__main__":
    unittest.main()


class TestCroatianNumtagRulings(unittest.TestCase):
    def test_decimals_read_digit_by_digit(self):
        self.assertEqual(pronounce_number(3.14, "hr"), "tri zarez jedan četiri")
        self.assertEqual(pronounce_number(2.25, "hr"), "dva zarez dva pet")

    def test_one_over_one(self):
        self.assertEqual(pronounce_fraction("1/1", "hr"), "jedan")

    def test_fraction_denominators_past_ten(self):
        self.assertEqual(pronounce_fraction("1/11", "hr"), "jedna jedanaestina")
        self.assertEqual(pronounce_fraction("1/1000000", "hr"), "jedna milijuntina")

    def test_thousand_after_a_numerator_ending_in_one(self):
        self.assertEqual(pronounce_number(21000, "hr"), "dvadeset jedna tisuća")

    def test_scientific_form_is_the_ordinal_power(self):
        # numtag's first spelling (HJP, Papers/Languages/Slavic/Serbo-Croatian/hjp_croatian_numeral_entries.txt line 34: «broj 10 na šestu potenciju»); its variant "kratko" is "četiri puta deset na jedan"
        self.assertEqual(pronounce_number(40, "hr", scientific=True), "četiri puta deset na prvu potenciju")
        self.assertEqual(pronounce_number(0.00015, "hr", scientific=True),
                         "jedan zarez pet puta deset na minus četvrtu potenciju")
        self.assertEqual(pronounce_number(-1234, "hr", scientific=True),
                         "minus jedan zarez dva tri četiri puta deset na treću potenciju")

    def test_values_from_ten_to_the_fifteen_read_in_words(self):
        self.assertEqual(pronounce_number(10 ** 15, "hr"), "bilijarda")
        self.assertEqual(pronounce_number(10 ** 17, "hr"), "sto bilijardi")
        self.assertEqual(pronounce_number(10 ** 18, "hr"), "jedan puta deset na osamnaestu potenciju")
