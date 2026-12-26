"""Luxembourgish reads and speaks through its numtag lexicon, and a German number in an lb text still reads."""
import unittest

from ovos_number_parser import (extract_number, extract_number_spans, is_fractional, is_ordinal,
                                numbers_to_digits, pronounce_fraction, pronounce_number, pronounce_ordinal)
from ovos_number_parser.util import GrammaticalGender, Scale


class TestReading(unittest.TestCase):

    def test_luxembourgish_words(self):
        for text, value in (("Volume op fofzeg", 50), ("Et kascht eenavéierzeg Euro.", 41),
                            ("an zwanzeg Minutten", 20), ("zweehonnertdräi Leit", 203),
                            ("zwou Milliounen Awunner", 2000000)):
            with self.subTest(text=text):
                self.assertEqual(extract_number(text, "lb"), value)
                self.assertEqual(extract_number_spans(text, "lb-LU")[0].value, value)

    def test_ordinal_and_fraction(self):
        self.assertEqual(is_ordinal("zweeten", "lb"), 2)
        self.assertEqual(is_fractional("dräi Véierel", "lb"), 0.75)

    def test_numbers_to_digits(self):
        self.assertEqual(numbers_to_digits("Volume op fofzeg", "lb"), "Volume op 50")

    def test_german_words_with_no_luxembourgish_number(self):
        self.assertEqual(extract_number("zwanzig Euro", "lb"), 20)
        self.assertEqual(numbers_to_digits("Volume op fünfzig", "lb"), "Volume op 50")
        self.assertEqual(is_ordinal("zweiten", "lb"), 2)
        self.assertEqual(is_fractional("drei Viertel", "lb"), 0.75)
        self.assertEqual(numbers_to_digits("um 13.30 Uhr", "lb"), "um 13:30 Uhr")

    def test_german_text_with_words_of_both_languages(self):
        """"sechs", "null" and digits are words of both: 2.6 is "zwei Komma sechs", and not 6."""
        for text, value in (("zwei Komma sechs", 2.6), ("null Komma fünf", 0.5),
                            ("drei Minuten und sechs Sekunden", 3), ("Volume auf fünfzig in 10 Minuten", 50),
                            ("Stelle den Timer auf zwanzig Minuten um 7 Uhr", 20),
                            ("Wecker um fünf Uhr am 3. Oktober", 5), ("zwanzig Uhr sechs", 20),
                            ("fünf Euro und sechs Cent", 5)):
            with self.subTest(text=text):
                self.assertEqual(extract_number(text, "lb"), value)
        self.assertEqual(numbers_to_digits("drei Minuten und sechs Sekunden", "lb"), "3 Minuten und 6 Sekunden")
        self.assertEqual(is_fractional("sechs Siebtel", "lb"), 6 / 7)

    def test_a_number_that_only_luxembourgish_has_keeps_the_text_luxembourgish(self):
        for text, value in (("dräi Euro an zwanzig Cent", 3), ("eng Stonn an zwanzig Minutten", 1),
                            ("sechs Euro a fofzeg Cent", 6), ("Um 7 Auer an zwanzeg Minutten", 7)):
            with self.subTest(text=text):
                self.assertEqual(extract_number(text, "lb"), value)

    def test_no_number(self):
        self.assertIs(extract_number("Moien, wéi geet et?", "lb"), False)


class TestSpeaking(unittest.TestCase):

    def test_cardinals(self):
        """The Eifeler Regel drops the n of "an" before v, f and s ("eenavéierzeg"); 1 alone is "eent"."""
        for number, spoken in ((1, "eent"), (-1, "minus eent"), (21, "eenanzwanzeg"), (41, "eenavéierzeg"),
                               (55, "fënnefafofzeg"), (66, "sechsasechzeg"), (88, "aachtanachtzeg")):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "lb"), spoken)

    def test_ordinals(self):
        self.assertEqual(pronounce_ordinal(41, "lb"), "eenavéierzegsten")
        self.assertEqual(pronounce_ordinal(41, "lb", gender=GrammaticalGender.FEMININE), "eenavéierzegst")

    def test_long_scale(self):
        self.assertEqual(pronounce_number(10 ** 9, "lb"), "eng Milliard")
        self.assertEqual(pronounce_number(10 ** 9, "lb", scale=Scale.LONG), "eng Milliard")

    def test_fractions(self):
        """A fraction that is a whole number reads as the number: 4/2 is 2, 200/2 is 100."""
        for fraction, spoken in (("3/4", "dräi Véierel"), ("2/2", "eent"), ("4/2", "zwee"),
                                 ("6/2", "dräi"), ("200/2", "honnert"), ("0/2", "null"), ("-4/2", "minus zwee")):
            with self.subTest(fraction=fraction):
                self.assertEqual(pronounce_fraction(fraction, "lb"), spoken)


if __name__ == "__main__":
    unittest.main()
