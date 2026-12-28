"""Lithuanian speaks through numtag."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number
from ovos_number_parser.util import GrammaticalGender

F = GrammaticalGender.FEMININE


class TestLithuanian(unittest.TestCase):

    def test_a_count_of_thousands_names_the_thousand(self):
        """CLDR 48 lt.xml, %spellout-cardinal-masculine, 2000: «$(cardinal,one{tūkstantis}few{tūkstančiai}other{tūkstančių})$»,
        and the CLDR plural rules put a round hundred in "other"."""
        self.assertEqual(pronounce_number(100000, "lt"), "šimtas tūkstančių")
        self.assertEqual(pronounce_number(200000, "lt"), "du šimtai tūkstančių")
        self.assertEqual(pronounce_number(-100000, "lt"), "minus šimtas tūkstančių")

    def test_the_scale_noun_agrees_with_its_count(self):
        """1 takes the singular, 2 to 9 the nominative plural (CLDR 48 plural rules lt: one, few, other)."""
        for number, spoken in ((2 * 10 ** 6, "du milijonai"), (5 * 10 ** 6, "penki milijonai"),
                               (11 * 10 ** 6, "vienuolika milijonų"), (21 * 10 ** 6, "dvidešimt vienas milijonas"),
                               (2 * 10 ** 9, "du milijardai"), (2 * 10 ** 12, "du trilijonai")):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "lt"), spoken)

    def test_the_decimals_keep_the_gender_of_the_call(self):
        self.assertEqual(pronounce_number(2.5, "lt"), "du kablelis penki")
        self.assertEqual(pronounce_number(2.5, "lt", gender=F), "dvi kablelis penkios")
        self.assertEqual(pronounce_number(21, "lt", gender=F), "dvidešimt viena")

    def test_a_fraction_reads_its_decimal_value(self):
        self.assertEqual(pronounce_fraction("1/2", "lt"), "nulis kablelis penki")
        self.assertEqual(pronounce_fraction("3/4", "lt"), "nulis kablelis septyni penki")


if __name__ == "__main__":
    unittest.main()
