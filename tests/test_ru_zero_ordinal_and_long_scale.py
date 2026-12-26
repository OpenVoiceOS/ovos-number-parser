"""Russian: the zero ordinal, the count before a scale word, and the long scale.

Expected values:

- Zero: CLDR RBNF ``ru`` gives "нулевой" (spellout-ordinal-masculine) and
  "нулевое" (spellout-ordinal-neuter). ru.wiktionary "нулевой" declines it as
  an adjective of type 1b, so the feminine is "нулевая".
- The count before a scale word: CLDR RBNF ``ru`` spellout-cardinal,
  ``1000000: ←%spellout-cardinal-masculine← $(cardinal,one{миллион}
  few{миллиона}other{миллионов})$``. A count in the plural category "one"
  (21, 101) takes "миллион".
- The scales: numtag writes the short-scale names for both scales, 10^12
  триллион and 10^15 квадриллион.
"""
import unittest

from ovos_number_parser import pronounce_number
from ovos_number_parser.util import GrammaticalGender, Scale


class TestRussianZeroOrdinal(unittest.TestCase):
    def test_zero_ordinal_in_each_gender(self):
        for gender, expected in ((GrammaticalGender.MASCULINE, "нулевой"),
                                 (GrammaticalGender.FEMININE, "нулевая"),
                                 (GrammaticalGender.NEUTRAL, "нулевое")):
            with self.subTest(gender=gender.name):
                self.assertEqual(
                    pronounce_number(0, "ru", ordinals=True, gender=gender),
                    expected)

    def test_zero_cardinal_stays(self):
        self.assertEqual(pronounce_number(0, "ru"), "ноль")


class TestRussianScaleCount(unittest.TestCase):
    def test_count_ending_in_one_takes_the_singular(self):
        for number, expected in (
                (21 * 10 ** 6, "двадцать один миллион"),
                (101 * 10 ** 9, "сто один миллиард"),
                (22 * 10 ** 6, "двадцать два миллиона"),
                (11 * 10 ** 6, "одиннадцать миллионов"),
                (21000, "двадцать одна тысяча")):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "ru"), expected)


class TestRussianScaleIgnoresLongScale(unittest.TestCase):
    """numtag writes the Russian names of the short scale for both scales."""

    def assertBoth(self, cases, **kwargs):
        for number, expected in cases:
            for scale in (Scale.LONG, Scale.SHORT):
                with self.subTest(number=number, scale=scale.name):
                    self.assertEqual(
                        pronounce_number(number, "ru", scale=scale, **kwargs),
                        expected)

    def test_cardinal(self):
        self.assertBoth([
            (10 ** 9 + 1, "миллиард один"),
            (10 ** 12 + 1, "триллион один"),
            (2 * 10 ** 12, "два триллиона"),
            (10 ** 15 + 1, "квадриллион один"),
            (10 ** 18 + 1, "квинтиллион один"),
            (10 ** 19 + 1, "десять квинтиллионов один"),
            (2 * 10 ** 21, "два секстиллиона"),
            (1_500_000_000, "миллиард пятьсот миллионов"),
        ])

    def test_ordinal(self):
        self.assertBoth([(10 ** 12 + 1, "триллион первый")], ordinals=True)


if __name__ == "__main__":
    unittest.main()
