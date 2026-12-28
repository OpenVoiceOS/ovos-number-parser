"""Italian numbers are spoken by numtag; the bare form stays "uno" and "ventuno"."""
import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestItalianNumtagWriter(unittest.TestCase):
    def test_negative_thousand_is_mille(self):
        self.assertEqual(pronounce_number(-1000, "it"), "meno mille")

    def test_default_gender_is_the_bare_form(self):
        self.assertEqual(pronounce_number(1, "it"), "uno")
        self.assertEqual(pronounce_number(21, "it"), "ventuno")
        self.assertEqual(pronounce_number(21, "it", gender=GrammaticalGender.MASCULINE),
                         "ventuno")

    def test_feminine_one(self):
        self.assertEqual(pronounce_number(1, "it", gender=GrammaticalGender.FEMININE), "una")

    def test_a_million_scale_word_is_a_separate_word(self):
        self.assertEqual(pronounce_number(123456789, "it"),
                         "centoventitré milioni quattrocentocinquantaseimilasettecentottantanove")

    def test_ordinals(self):
        self.assertEqual(pronounce_ordinal(21, "it"), "ventunesimo")
        self.assertEqual(pronounce_ordinal(3, "it", gender=GrammaticalGender.FEMININE), "terza")

    def test_past_numtag_maximum_reads_scientifically(self):
        self.assertEqual(pronounce_number(10 ** 42, "it"),
                         "uno per dieci elevato alla quarantadue")

    def test_scientific_mantissa_takes_no_gender(self):
        feminine = GrammaticalGender.FEMININE
        for value, expected in [(10 ** 45, "uno per dieci elevato alla quarantacinque"),
                                (-10 ** 31, "meno uno per dieci elevato alla trentuno")]:
            with self.subTest(value=value):
                self.assertEqual(pronounce_number(value, "it", gender=feminine), expected)
        self.assertEqual(pronounce_number(10 ** 20, "it", scientific=True, gender=feminine),
                         "uno per dieci elevato alla venti")


if __name__ == "__main__":
    unittest.main()
