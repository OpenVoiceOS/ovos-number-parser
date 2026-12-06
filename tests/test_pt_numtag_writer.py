"""Portuguese numbers are spoken by numtag, per variety."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender, Scale


class TestPortugueseNumtagWriter(unittest.TestCase):

    def test_region_picks_the_variety(self):
        for lang, spoken in (("pt-PT", "dezasseis"), ("pt", "dezasseis"), ("pt-AO", "dezasseis"),
                             ("pt-BR", "dezesseis"), ("pt_BR", "dezesseis")):
            with self.subTest(lang=lang):
                self.assertEqual(pronounce_number(16, lang), spoken)

    def test_scale_follows_the_variety(self):
        self.assertEqual(pronounce_number(10 ** 9, "pt-BR"), "um bilhão")
        self.assertEqual(pronounce_number(10 ** 9, "pt-PT"), "mil milhões")
        self.assertEqual(pronounce_number(10 ** 9, "pt-PT", scale=Scale.SHORT), "um bilião")
        self.assertEqual(pronounce_number(10 ** 12, "pt-BR", scale=Scale.LONG), "um bilhão")

    def test_gender(self):
        self.assertEqual(pronounce_number(2000, "pt-PT", gender=GrammaticalGender.FEMININE),
                         "duas mil")
        self.assertEqual(pronounce_ordinal(21, "pt-BR", gender=GrammaticalGender.FEMININE),
                         "vigésima primeira")

    def test_conjunction_before_the_last_class(self):
        # Gramática do Português (Gulbenkian), p. 932: "2 300 000 – dois milhões e trezentos mil"
        for lang in ("pt-PT", "pt-BR"):
            with self.subTest(lang=lang):
                self.assertEqual(pronounce_number(2_300_000, lang), "dois milhões e trezentos mil")
                self.assertEqual(pronounce_number(2_007_000, lang), "dois milhões e sete mil")

    def test_ordinal_of_four_hundred(self):
        # Said Ali, Gramática elementar: "quadringentésimo"
        self.assertEqual(pronounce_ordinal(400, "pt-PT"), "quadringentésimo")
        self.assertEqual(pronounce_ordinal(401, "pt-BR"), "quadringentésimo primeiro")

    def test_short_scale_ordinal_past_a_sextillion(self):
        self.assertEqual(pronounce_ordinal(10 ** 24, "pt-BR"), "septilionésimo")

    def test_whole_float_reads_as_the_integer(self):
        self.assertEqual(pronounce_number(2.0, "pt-PT"), "dois")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "pt-PT")

    def test_zero_denominator_raises(self):
        with self.assertRaises(ZeroDivisionError):
            pronounce_fraction("1/0", "pt-BR")

    def test_fraction_over_one_is_a_whole_number(self):
        # numtag refuses n/1, and the generic fallback reads the ordinal "primeiro"
        for lang, fraction, spoken in (("pt-PT", "2/1", "dois"), ("pt-BR", "7/1", "sete")):
            with self.subTest(lang=lang, fraction=fraction):
                self.assertEqual(pronounce_fraction(fraction, lang), spoken)


if __name__ == "__main__":
    unittest.main()
