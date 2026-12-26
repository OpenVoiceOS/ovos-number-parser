"""pronounce_ordinal reads Russian ordinals with the Russian engine.

Expected values come from *Правила русской орфографии и пунктуации* (1956),
§ 82, п. 2: "Порядковые числительные, последним элементом которых является
-сотый, -тысячный, -миллионный и т.д., если первая часть их написана
буквами, например: восьмисотый, двадцатипятитысячный,
стовосьмидесятитрёхмиллионный, но: восемьдесят шестой, тысяча девятьсот
сорок первый." *Русская грамматика* (1980), § 1367, writes "тысяча девятьсот
семьдесят шесть", with no "одна" before "тысяча".
"""
import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender, Scale


class TestRussianPronounceOrdinal(unittest.TestCase):
    def assertReads(self, cases, **kwargs):
        for number, expected in cases:
            with self.subTest(number=number, **{k: str(v) for k, v in kwargs.items()}):
                self.assertEqual(pronounce_ordinal(number, "ru", **kwargs), expected)

    def test_rules_1956_examples(self):
        self.assertReads([
            (86, "восемьдесят шестой"),
            (1941, "тысяча девятьсот сорок первый"),
            (800, "восьмисотый"),
            (25000, "двадцатипятитысячный"),
            (183000000, "стовосьмидесятитрёхмиллионный"),
        ])

    def test_no_odna_before_tysyacha(self):
        # "в тысяча девятьсот восемьдесят пятом году"
        self.assertReads([
            (1001, "тысяча первый"),
            (1985, "тысяча девятьсот восемьдесят пятый"),
        ])
        self.assertReads([(1985, "тысяча девятьсот восемьдесят пятая")],
                         gender=GrammaticalGender.FEMININE)
        self.assertReads([(1985, "тысяча девятьсот восемьдесят пятое")],
                         gender=GrammaticalGender.NEUTRAL)

    def test_million_ordinals(self):
        self.assertReads([
            (10 ** 6, "миллионный"),
            (2 * 10 ** 6, "двухмиллионный"),
            (10 ** 6 + 1, "миллион первый"),
        ])

    def test_same_reading_as_pronounce_number(self):
        for number in (21, 1941, 2000, 10 ** 6, 10 ** 9):
            for gender in GrammaticalGender:
                with self.subTest(number=number, gender=gender.name):
                    self.assertEqual(
                        pronounce_ordinal(number, "ru", gender=gender),
                        pronounce_number(number, "ru", ordinals=True, gender=gender))

    def test_zero_keeps_its_ordinal(self):
        # CLDR RBNF ru "spellout-ordinal": 0 is "нулевой"
        self.assertEqual(pronounce_ordinal(0, "ru"), "нулевой")

    def test_scale_does_not_change_the_reading(self):
        # numtag writes the short-scale names for both scales
        self.assertEqual(pronounce_ordinal(10 ** 12, "ru", scale=Scale.LONG), "триллионный")
        self.assertEqual(pronounce_ordinal(10 ** 12, "ru", scale=Scale.SHORT), "триллионный")

    def test_zero_in_each_gender(self):
        # ru.wiktionary "нулевой" declines as an adjective of type 1b
        for gender, expected in ((GrammaticalGender.FEMININE, "нулевая"),
                                 (GrammaticalGender.NEUTRAL, "нулевое")):
            with self.subTest(gender=gender.name):
                self.assertEqual(pronounce_ordinal(0, "ru", gender=gender),
                                 expected)
        self.assertEqual(pronounce_ordinal(0.0, "ru"), "нулевой")

    def test_round_scale_names(self):
        self.assertReads([(10 ** 12, "триллионный"),
                          (10 ** 15, "квадриллионный"),
                          (-10 ** 12, "минус триллионный")])
        for number in (10 ** 18, 10 ** 24, -10 ** 24):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "ru")

    def test_no_ordinal_past_the_scale_words(self):
        # the engine names no power 10^96 or above in the short scale, and
        # none at 10^69 or 10^93 in the long scale, so these stay on the RBNF
        # fallback, which has no rule for them either
        for number, scale in ((10 ** 96, Scale.SHORT), (10 ** 99, Scale.SHORT),
                              (10 ** 96 + 1000, Scale.SHORT),
                              (10 ** 69, Scale.LONG), (10 ** 93, Scale.LONG)):
            with self.subTest(number=len(str(number)) - 1, scale=scale.name):
                with self.assertRaises(NotImplementedError):
                    pronounce_ordinal(number, "ru", scale=scale)

if __name__ == "__main__":
    unittest.main()
