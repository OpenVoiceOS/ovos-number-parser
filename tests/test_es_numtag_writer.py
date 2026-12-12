"""Spanish numbers are spoken by numtag: the bare "uno" and the form before a noun "un"."""
import unittest

from ovos_number_parser import pronounce_number
from ovos_number_parser.util import DigitPronunciation, GrammaticalGender


class TestSpanishNumtagWriter(unittest.TestCase):
    def test_default_gender_is_the_bare_form(self):
        # DPD "uno" § 2: "uno" stands alone, "un" stands before a masculine noun
        for gender in (None, GrammaticalGender.MASCULINE):
            with self.subTest(gender=gender):
                self.assertEqual(pronounce_number(21, "es", gender=gender), "veintiuno")
                self.assertEqual(pronounce_number(31, "es", gender=gender), "treinta y uno")

    def test_neutral_is_the_form_before_a_noun(self):
        neutral = GrammaticalGender.NEUTRAL
        self.assertEqual(pronounce_number(21, "es", gender=neutral), "veintiún")
        self.assertEqual(pronounce_number(31, "es", gender=neutral), "treinta y un")

    def test_feminine(self):
        feminine = GrammaticalGender.FEMININE
        self.assertEqual(pronounce_number(21, "es", gender=feminine), "veintiuna")
        self.assertEqual(pronounce_number(21000, "es", gender=feminine), "veintiuna mil")

    def test_decimals_are_read_digit_by_digit_unless_asked(self):
        self.assertEqual(pronounce_number(3.14, "es"), "tres coma uno cuatro")
        self.assertEqual(pronounce_number(3.14, "es", digits=DigitPronunciation.FULL_NUMBER),
                         "tres coma catorce")

    def test_regional_tags_read_as_es(self):
        for lang in ("es-ES", "es-MX", "es-CO"):
            with self.subTest(lang=lang):
                self.assertEqual(pronounce_number(2021, lang), "dos mil veintiuno")

    def test_past_numtag_maximum_reads_scientifically(self):
        self.assertEqual(pronounce_number(10 ** 100, "es"),
                         "uno por diez elevado a cien")


if __name__ == "__main__":
    unittest.main()
