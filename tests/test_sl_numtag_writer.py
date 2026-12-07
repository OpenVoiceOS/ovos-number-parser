"""Slovenian numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestSlovenianNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_sl")

    def test_a_bare_number_reads_the_counting_form(self):
        # sl.wiktionary «dva»: «When counting or reciting numbers, the feminine form dvé is formally
        # used»; «en»: «the feminine form ena is normally used»; «trije»: «the feminine form trí»
        self.assertEqual(pronounce_number(1, "sl"), "ena")
        self.assertEqual(pronounce_number(2, "sl"), "dve")
        self.assertEqual(pronounce_number(3, "sl"), "tri")
        self.assertEqual(pronounce_number(102, "sl"), "sto dve")

    def test_neuter_two_is_the_feminine_form(self):
        # sl.wiktionary «dve»: «two (feminine and neuter)»
        self.assertEqual(pronounce_number(2, "sl", gender=GrammaticalGender.NEUTRAL), "dve")

    def test_a_count_of_millions_agrees_with_the_masculine_noun(self):
        # SSKJ² «milijón»: «dva milijona in pol»; sl.wiktionary «trije» is the masculine form
        self.assertEqual(pronounce_number(2000000, "sl"), "dva milijona")
        self.assertEqual(pronounce_number(3000000, "sl"), "trije milijoni")

    def test_hundreds_and_thousands(self):
        # SSKJ² «dvesto»: «dvesto deset kilometrov»; Slovenski pravopis člen 544: «dva tisoč»
        self.assertEqual(pronounce_number(210, "sl"), "dvesto deset")
        self.assertEqual(pronounce_number(2000, "sl"), "dva tisoč")

    def test_ordinals(self):
        # SSKJ² «prvi», «četrti», «enaindvajseti», «milijonti», «tisoči»
        self.assertEqual(pronounce_ordinal(1, "sl"), "prvi")
        self.assertEqual(pronounce_ordinal(4, "sl"), "četrti")
        self.assertEqual(pronounce_ordinal(21, "sl"), "enaindvajseti")
        self.assertEqual(pronounce_ordinal(1000, "sl"), "tisoči")
        self.assertEqual(pronounce_ordinal(1000000, "sl"), "milijonti")

    def test_a_zeroth_is_a_word(self):
        # SSKJ² «nič»: «ničta končnica», «približevati se ničti vrednosti»
        self.assertEqual(pronounce_ordinal(0, "sl"), "ničti")

    def test_ordinal_follows_the_gender_of_the_noun(self):
        # SSKJ² «četrti»: «četrta vrsta v parterju», «četrto nadstropje»
        self.assertEqual(pronounce_ordinal(4, "sl", gender=GrammaticalGender.FEMININE), "četrta")
        self.assertEqual(pronounce_ordinal(4, "sl", gender=GrammaticalGender.NEUTRAL), "četrto")

    def test_ordinals_flag_reads_the_ordinal(self):
        self.assertEqual(pronounce_number(4, "sl", ordinals=True), "četrti")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "sl")

    def test_a_decimal_reads_digit_by_digit(self):
        self.assertEqual(pronounce_number(2.5, "sl"), "dve cela pet")

    def test_a_hundredth_and_a_thousandth_are_nouns(self):
        # SSKJ² «stoti»: «stoti del celote stotina»; «tisoči»: «tisoči del česa tisočina»
        self.assertEqual(pronounce_fraction("1/100", "sl"), "ena stotina")
        self.assertEqual(pronounce_fraction("1/1000", "sl"), "ena tisočina")


if __name__ == "__main__":
    unittest.main()
