"""German and Swedish cardinal spellings around "tausend"/"tusen" and larger scales."""
import unittest

from ovos_number_parser import pronounce_number


class TestCardinalSpellings(unittest.TestCase):
    def test_german_ein_before_tausend(self):
        self.assertEqual(pronounce_number(101000, "de"),
                         "einhunderteintausend")
        self.assertEqual(pronounce_number(201000, "de"),
                         "zweihunderteintausend")
        self.assertEqual(pronounce_number(1000, "de"), "eintausend")

    def test_german_ein_before_million(self):
        # Duden: "Million" is feminine ("die Million"), so a count that ends in
        # 1 takes "eine" before it; ICU 78.3 spellout-cardinal gives the same.
        self.assertEqual(pronounce_number(101000000, "de"),
                         "einhunderteine Millionen")
        self.assertEqual(pronounce_number(1000000, "de"), "eine Million")

    def test_swedish_ett_joins_tusen(self):
        # The trailing scale separator is intentional in this package.
        self.assertEqual(pronounce_number(1000, "sv"), "ettusen ")
        self.assertEqual(pronounce_number(31000, "sv"),
                         "trettioettusen ")
        self.assertEqual(pronounce_number(81000, "sv"),
                         "\u00e5ttioettusen ")


if __name__ == "__main__":
    unittest.main()
