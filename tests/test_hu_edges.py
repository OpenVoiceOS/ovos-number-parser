"""Edge-path tests for the Hungarian number module."""
import unittest

from ovos_number_parser import (extract_number, extract_number_spans, pronounce_fraction,
                                pronounce_number, pronounce_ordinal)


class TestHungarianEdges(unittest.TestCase):
    def test_negative_fraction(self):
        self.assertAlmostEqual(
            extract_number("mínusz két harmad", lang="hu"), -2 / 3)

    def test_bare_egesz_defaults_to_tenths(self):
        self.assertEqual(extract_number("öt egész kettő", lang="hu"), 5.2)


    def test_extract_numbers(self):
        for text, expected in (("öt macska és három kutya", [5, 3]),
                               ("nincs itt szám", [])):
            with self.subTest(text=text):
                self.assertEqual(
                    [span.value for span in extract_number_spans(text, "hu")], expected)

    def test_pronounce_fraction(self):
        self.assertEqual(pronounce_fraction("1/2", "hu"), "fél")
        self.assertEqual(pronounce_fraction("1/4", "hu"), "egy negyed")

    def test_pronounce_decimals(self):
        self.assertEqual(pronounce_number(5.2, "hu", places=1), "öt egész két tized")

    def test_scale_group_of_one_is_hyphenated(self):
        # above 2000 Hungarian hyphenates at every thousand-group boundary,
        # including when a million/billion group is exactly one
        cases = [
            (1000001, "egymillió-egy"),
            (1000100, "egymillió-száz"),
            (1234567, "egymillió-kétszázharmincnégyezer-ötszázhatvanhét"),
            (1001000, "egymillió-ezer"),
            (2001001, "kétmillió-ezer-egy"),
            (1000000001, "egymilliárd-egy"),
            (1001000000, "egymilliárd-egymillió"),
        ]
        for n, expected in cases:
            self.assertEqual(pronounce_number(n, "hu"), expected, n)

    def test_scale_group_of_one_still_bare_when_standalone(self):
        # a bare thousand/million group keeps no trailing hyphen or "egy"
        self.assertEqual(pronounce_number(1000, "hu"), "ezer")
        self.assertEqual(pronounce_number(1500, "hu"), "ezerötszáz")
        self.assertEqual(pronounce_number(1000000, "hu"), "egymillió")
        self.assertEqual(pronounce_number(1000000000, "hu"), "egymilliárd")

    def test_large_number_round_trip(self):
        for n in (1000001, 1001000, 1234567, 2001001, 1000000001,
                  1001000000):
            self.assertEqual(extract_number(pronounce_number(n, "hu"), lang="hu"), n, n)

    def test_pronounce_ordinal_large(self):
        self.assertEqual(pronounce_ordinal(1000, "hu"), "ezredik")
        self.assertEqual(pronounce_ordinal(1000000, "hu"), "egymilliomodik")


if __name__ == "__main__":
    unittest.main()
