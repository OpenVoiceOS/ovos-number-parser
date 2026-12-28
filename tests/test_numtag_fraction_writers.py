"""Fractions and Hindi numbers are spoken by numtag.

The expected values are the written forms of the cited rules, not output of
the code under test.
"""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number

#: language, fraction, spoken form
FRACTIONS = [
    # Rechtschreibrat 2024 § 56(6) E5: "ein Drittel, [...] um drei Viertel größer"
    ("de", "2/3", "zwei Drittel"),
    ("de", "3/4", "drei Viertel"),
    # e-ANS § 7.3: "een half"; "twee derde"
    ("nl", "1/2", "een half"),
    ("nl", "2/3", "twee derde"),
    # Japanese and Chinese name the denominator first: 三分の二, 三分之二
    ("ja", "2/3", "三分の二"),
    ("zh", "2/3", "三分之二"),
    # Hindi: आधा one half, पौन three quarters
    ("hi", "1/2", "आधा"),
    ("hi", "3/4", "पौन"),
    # Võro is served as Estonian («pool», one half) and Dotyali as Nepali («आधा», one half)
    ("vro", "1/2", "pool"),
    ("dty", "1/2", "आधा"),
]


class TestNumtagFractions(unittest.TestCase):
    def test_numtag_speaks_the_fraction(self):
        for lang, fraction, spoken in FRACTIONS:
            with self.subTest(lang=lang, fraction=fraction):
                self.assertEqual(pronounce_fraction(fraction, lang), spoken)

    def test_language_without_a_numtag_fraction_keeps_its_own_reading(self):
        # numtag has no fraction form for tr and ar
        self.assertEqual(pronounce_fraction("1/2", "tr"), "yarım")
        self.assertEqual(pronounce_fraction("3/4", "tr"), "dörtte üç")
        self.assertEqual(pronounce_fraction("1/2", "ar"), "نصف")

    def test_zero_denominator_still_raises(self):
        for lang in ("de", "tr"):
            with self.subTest(lang=lang):
                with self.assertRaises(ZeroDivisionError):
                    pronounce_fraction("1/0", lang)


class TestHindiWriter(unittest.TestCase):
    def test_numbers(self):
        # पंद्रह 15, चवालीस 44, निन्यानवे 99
        for number, spoken in [(15, "पंद्रह"), (44, "चवालीस"), (99, "निन्यानवे")]:
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "hi"), spoken)


if __name__ == "__main__":
    unittest.main()
