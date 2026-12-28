"""Ukrainian numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


def _numtag_apostrophe(text):
    """The source prints the apostrophe as U+2019; numtag writes U+02BC."""
    return text.replace("’", "ʼ")


class TestUkrainianNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_uk")

    def test_textbook_readings(self):
        # Кравчук, Янченко, Математика 5 (2022), p. 28, exercises in words; p. 31 «сто сімдесят п’ять»
        # (scale/kravchuk_yanchenko2022_matematyka5.pdf)
        for number, spoken in [
                (175, "сто сімдесят п’ять"),
                (105272307, "сто п’ять мільйонів двісті сімдесят дві тисячі триста сім"),
                (4300047200, "чотири мільярди триста мільйонів сорок сім тисяч двісті"),
                (720073240027, "сімсот двадцять мільярдів сімдесят три мільйони двісті сорок тисяч двадцять сім")]:
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "uk"), _numtag_apostrophe(spoken))

    def test_short_scale_names(self):
        # Кравчук, Янченко, p. 31: «1 000 000 000 000 — один трильйон; 1 000 000 000 000 000 — один квадрильйон»
        self.assertEqual(pronounce_number(10 ** 12, "uk"), "один трильйон")
        self.assertEqual(pronounce_number(10 ** 15, "uk"), "один квадрильйон")

    def test_one_takes_the_gender_of_the_noun(self):
        # en.wiktionary «один»: masculine один, feminine одна, neuter одне (wikt-en-uk-odyn.txt)
        self.assertEqual(pronounce_number(1, "uk"), "один")
        self.assertEqual(pronounce_number(1, "uk", gender=GrammaticalGender.FEMININE), "одна")
        self.assertEqual(pronounce_number(1, "uk", gender=GrammaticalGender.NEUTRAL), "одне")

    def test_neuter_two_is_the_masculine_form(self):
        # CLDR RBNF uk (Papers/Languages/Slavic/Ukrainian/numerals/scale/cldr_rbnf_uk_c32c5fa4.xml), %spellout-cardinal-neuter: «2: два;»
        self.assertEqual(pronounce_number(2, "uk", gender=GrammaticalGender.NEUTRAL), "два")
        self.assertEqual(pronounce_number(2, "uk", gender=GrammaticalGender.FEMININE), "дві")

    def test_ordinal_follows_the_gender_of_the_noun(self):
        # en.wiktionary «третій»: третій (m.), третє (n.), третя (f.) (wikt-en-uk-tretij.txt)
        self.assertEqual(pronounce_ordinal(3, "uk"), "третій")
        self.assertEqual(pronounce_ordinal(3, "uk", gender=GrammaticalGender.FEMININE), "третя")
        self.assertEqual(pronounce_ordinal(3, "uk", gender=GrammaticalGender.NEUTRAL), "третє")

    def test_eight_hundredth(self):
        # CLDR RBNF uk, spellout-ordinal-masculine: «вісьмисотий» (scale/cldr_rbnf_uk_c32c5fa4.xml)
        self.assertEqual(pronounce_ordinal(800, "uk"), "вісьмисотий")


if __name__ == "__main__":
    unittest.main()
