"""Register-aware Arabic pronunciation and Arabic dialect language-code
routing.

Gold strings for the oblique (genitive/accusative) forms take the closed set
that declines: the nominative dual ending -ān and the nominative
sound-masculine-plural (tens) ending -ūn are both spelled with two letters
(``ان``/``ون``) and both become the two-letter oblique ending -īn (``ين``).
Citation: Karin C.
Ryding, "A Reference Grammar of Modern Standard Arabic" (Cambridge
University Press, 2005), section 9.2 (the dual) and section 9.5.2 (the
sound masculine plural / tens) on the nominative vs oblique case endings.

ISO 639-3 code meanings used below are from the SIL code table,
https://iso639-3.sil.org/code_tables/639/data, cross-checked against
Glottolog (https://glottolog.org).
"""
import unittest

from ovos_number_parser import (extract_number, pronounce_fraction, pronounce_number,
                                pronounce_ordinal, is_fractional, is_ordinal)


class TestArabicRegisterPronunciation(unittest.TestCase):
    """pronounce_number(..., case=...)."""

    def test_the_literary_default_is_the_nominative(self):
        for number in [0, 1, 2, 11, 12, 20, 22, 25, 42, 50, 99, 100, 123,
                       200, 223, 999, 1000, 1985, 2000, 2023, 2000000,
                       2000000000, -42, 5.2, 5.25]:
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, lang="ar"),
                                 pronounce_number(number, lang="ar", case="nominative"))

    def test_tens_oblique(self):
        expected = {20: 'عشرين', 30: 'ثلاثين', 40: 'أربعين', 50: 'خمسين',
                    60: 'ستين', 70: 'سبعين', 80: 'ثمانين', 90: 'تسعين'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_number(number, lang="ar", case="oblique"), spoken)

    def test_compound_tens_oblique(self):
        expected = {21: 'واحد وعشرين', 22: 'اثنين وعشرين',
                    25: 'خمسة وعشرين', 42: 'اثنين وأربعين',
                    66: 'ستة وستين', 99: 'تسعة وتسعين'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_number(number, lang="ar", case="oblique"), spoken)

    def test_duals_oblique(self):
        expected = {2: 'اثنين', 200: 'مئتين', 2000: 'ألفين',
                    2000000: 'مليونين', 2000000000: 'مليارين'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_number(number, lang="ar", case="oblique"), spoken)

    def test_hundreds_compounds_oblique(self):
        expected = {123: 'مئة وثلاثة وعشرين',
                    223: 'مئتين وثلاثة وعشرين',
                    # fatwa 23 of the Makkah Arabic Language Academy, after the Cairo Academy
                    # (1963): «ثلاث مئة بدلاً من ثلاث مائة، ومن ثلاثمائة»
                    999: 'تسع مئة وتسعة وتسعين',
                    1985: 'ألف وتسع مئة وخمسة وثمانين',
                    2023: 'ألفين وثلاثة وعشرين'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_number(number, lang="ar", case="oblique"), spoken)

    def test_scales_oblique(self):
        # 3-10 counted scale nouns and single/plural scale words are outside
        # the dual/tens closed set and are unaffected by case
        self.assertEqual(pronounce_number(3000, lang="ar", case="oblique"),
                         'ثلاثة آلاف')
        self.assertEqual(pronounce_number(1000000, lang="ar", case="oblique"),
                         'مليون')
        self.assertEqual(pronounce_number(1000000000, lang="ar", case="oblique"),
                         'مليار')

    def test_the_fraction_two_thirds_is_the_dual(self):
        # Wright (1896) vol. 1 §336: the fractions from a third to a tenth are the nouns ثلث to عشر
        self.assertEqual(pronounce_fraction("2/3", lang="ar"), 'ثلثان')

    def test_decimals_with_no_dual_or_ten_are_unaffected_by_case(self):
        # only the closed dual and tens sets inflect, so a decimal whose
        # words hold neither is the same in both cases
        for number in [5.5, 5.35, 0.5, -3.5]:
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_number(number, lang="ar", case="oblique"),
                    pronounce_number(number, lang="ar"))

    def test_negative_oblique(self):
        # CLDR RBNF common/rbnf/ar.xml (cldrVersion 50): "-x: ناقص >>;"
        self.assertEqual(pronounce_number(-42, lang="ar", case="oblique"),
                         'ناقص اثنين وأربعين')
        self.assertEqual(pronounce_number(-7, lang="ar", case="oblique"),
                         'ناقص سبعة')

    def test_ordinal_case_shows_only_in_the_tens(self):
        # 1st-19th and 100th are written the same in both cases; the tens of
        # 20th-99th decline like the cardinal tens (Ryding ch. 15 section 2.4)
        for number in [1, 2, 12, 100]:
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_number(number, lang="ar", ordinals=True, case="oblique"),
                    pronounce_number(number, lang="ar", ordinals=True))
        self.assertEqual(pronounce_number(25, lang="ar", ordinals=True, case="oblique"),
                         'الخامس والعشرين')
        for number in [1, 2, 12, 20, 21, 25, 100]:
            with self.subTest(number=number):
                self.assertEqual(
                    pronounce_ordinal(number, lang="ar"),
                    pronounce_number(number, lang="ar", ordinals=True))

    def test_top_level_pronounce_number_case_kwarg(self):
        self.assertEqual(pronounce_number(55, lang="ar", case="oblique"),
                         'خمسة وخمسين')
        self.assertEqual(pronounce_number(55, lang="ar"), 'خمسة وخمسون')
        self.assertEqual(pronounce_number(55, lang="ar", case="nominative"),
                         'خمسة وخمسون')


class TestArabicDialectResolution(unittest.TestCase):
    """The default case of each Arabic code, and the dispatch of the lect codes."""

    def test_the_literary_codes_default_to_the_nominative(self):
        for code in ["ar", "arb", "ar-SA", "ar-EG", "AR", "ar-x-something"]:
            with self.subTest(code=code):
                self.assertEqual(pronounce_number(20, lang=code), 'عشرون')

    def test_the_spoken_lects_default_to_the_oblique(self):
        # Omar 1975 (Hijazi) "talaatiin", Qafisheh 1970 (Gulf) "'iθneen", Dirr 1904 (Egyptian)
        # "etnen, itnen" and Ingham 1994 p. 56 (Najdi) "rajjālēn itnēn" give the -een/-iin forms only
        for code in ["ars", "acw", "afb", "arz", "apc", "ajp", "acm", "ary",
                     "aeb", "ayl", "ars-SA", "ARZ", "afb-KW"]:
            with self.subTest(code=code):
                self.assertEqual(pronounce_number(20, lang=code), 'عشرين')

    def test_codes_that_start_with_ar_and_are_no_arabic(self):
        # "arn" (Mapudungun) and "arc" (Official Aramaic) start with "ar" and are no Arabic
        for code in ["arn", "arc", ""]:
            with self.subTest(code=code):
                with self.assertRaises(NotImplementedError):
                    pronounce_number(20, lang=code)

    def test_dialects_pronounce_with_their_default_register(self):
        # a code missed by "startswith('ar')" (does not begin with "ar")
        for code in ["acw", "afb", "apc", "ajp", "acm"]:
            with self.subTest(code=code):
                # 55 has no entry in any lect's cardinal table, so it shows the
                # register and nothing else, which is what this test is about
                self.assertEqual(pronounce_number(55, lang=code),
                                 'خمسة وخمسين')

        # a lect with no lexicon of its own speaks the literary words in its register
        for code in ["acm"]:
            with self.subTest(code=code):
                self.assertEqual(pronounce_number(2, lang=code), 'اثنين')
                self.assertEqual(pronounce_number(200, lang=code), 'مئتين')

        # codes that DID already start with "ar" (ars, arz, ary, aeb, ayl)
        for code in ["ars", "arz", "ary", "aeb", "ayl"]:
            with self.subTest(code=code):
                self.assertEqual(pronounce_number(55, lang=code),
                                 'خمسة وخمسين')

        # the literary standard keeps the nominative default
        for code in ["ar", "arb"]:
            with self.subTest(code=code):
                self.assertEqual(pronounce_number(55, lang=code),
                                 'خمسة وخمسون')

    def test_explicit_case_overrides_dialect_default(self):
        self.assertEqual(
            pronounce_number(55, lang="afb", case="nominative"),
            'خمسة وخمسون')
        self.assertEqual(
            pronounce_number(55, lang="ar", case="oblique"),
            'خمسة وخمسين')

    def test_extract_number_dispatch(self):
        for code in ["acw", "afb", "apc", "ajp", "acm", "ars", "arz", "ary",
                     "aeb", "ayl", "arb"]:
            with self.subTest(code=code):
                self.assertEqual(
                    extract_number("خمسة وعشرون", lang=code), 25)
                # extraction already accepted both cases as input before
                # this change; dialect routing must not break that
                self.assertEqual(
                    extract_number("خمسة وعشرين", lang=code), 25)

    def test_pronounce_ordinal_dispatch(self):
        for code in ["acw", "afb", "apc", "ajp", "acm"]:
            with self.subTest(code=code):
                self.assertEqual(pronounce_ordinal(25, lang=code),
                                 'الخامس والعشرون')

    def test_is_fractional_dispatch(self):
        for code in ["acw", "afb", "apc", "ajp", "acm"]:
            with self.subTest(code=code):
                self.assertEqual(is_fractional("نصف", lang=code), 0.5)

    def test_is_ordinal_dispatch(self):
        for code in ["acw", "afb", "apc", "ajp", "acm"]:
            with self.subTest(code=code):
                self.assertEqual(is_ordinal("الخامس", lang=code), 5)


if __name__ == "__main__":
    unittest.main()
