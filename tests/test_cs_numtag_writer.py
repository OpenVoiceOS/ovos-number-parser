"""Czech numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestCzechNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_cs")

    def test_no_comma_between_classes(self):
        # IJP §791: «dva tisíce dvě stě třicet jedna»
        self.assertEqual(pronounce_number(2023, "cs"), "dva tisíce dvacet tři")
        self.assertEqual(pronounce_number(1234, "cs"), "tisíc dvě stě třicet čtyři")

    def test_a_compound_ending_in_one_is_jedna_by_default(self):
        # IJP §792: «dvacet jeden žák i dvacet jedna žáků»
        self.assertEqual(pronounce_number(21, "cs"), "dvacet jedna")
        self.assertEqual(pronounce_number(21, "cs", gender=GrammaticalGender.FEMININE), "dvacet jedna")

    def test_a_neuter_compound_ending_in_one_agrees(self):
        # inferred from IJP §792: the nominative agrees with the noun («dvacet jeden žák»)
        self.assertEqual(pronounce_number(21, "cs", gender=GrammaticalGender.NEUTRAL), "dvacet jedno")

    def test_a_million_counts_its_one(self):
        # IJP §791: «jeden milion tři sta tisíc sedm set osmdesát tři»; the module wrote «milion»
        self.assertEqual(pronounce_number(1000000, "cs"), "jeden milion")

    def test_minus(self):
        # IJP «minus»: «lze i: mínus»; the module wrote «mínus»
        self.assertEqual(pronounce_number(-5, "cs"), "minus pět")

    def test_zero_and_a_negative_number_have_an_ordinal(self):
        # the module raised ValueError for both
        self.assertEqual(pronounce_ordinal(0, "cs"), "nultý")
        self.assertEqual(pronounce_ordinal(-5, "cs"), "minus pátý")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "cs")

    def test_fractions_come_from_numtag(self):
        # SSČ «čtvrtina»: «dvě čtvrtiny»; the module wrote «dvě třetiny» alike
        self.assertEqual(pronounce_fraction("2/4", "cs"), "dvě čtvrtiny")
        self.assertEqual(pronounce_fraction("2/3", "cs"), "dvě třetiny")

    def test_the_ordinal_of_a_trilion(self):
        # ASCS «trilion»: «milion bilionů (10 18)»; numtag stops at 10 ** 18 - 1: numtag#730.
        # The module read the ordinal up to 10 ** 30.
        try:
            spoken = pronounce_ordinal(10 ** 18, "cs")
        except NotImplementedError as error:
            self.fail(str(error))
        self.assertEqual(spoken, "triliontý")


if __name__ == "__main__":
    unittest.main()
