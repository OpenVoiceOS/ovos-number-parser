import math
import unittest

from ovos_number_parser import extract_number, pronounce_number

INF_WORD = "бесконечность"

# magnitudes above the largest named Russian scale, including exact Python ints
# (whose str() carries no "e") and values past the float ceiling
FINITE_SWEEP = [
    1e60, 1e93, 1e120, 1e123, 1e150, 1e200, 1e303, 1e306, 1.7e308,
    10 ** 120, 10 ** 200, 10 ** 306, 10 ** 320, 10 ** 400, 2 ** 1024, 10 ** 500,
]


class TestRussianLargeNumbers(unittest.TestCase):
    def test_finite_never_empty(self):
        for x in FINITE_SWEEP:
            self.assertTrue(pronounce_number(x, lang="ru"), f"empty for {x!r}")

    def test_finite_never_infinity(self):
        for x in FINITE_SWEEP:
            self.assertNotIn(INF_WORD, pronounce_number(x, lang="ru"),
                             f"false infinity for {x!r}")

    def test_actual_infinity_still_spoken(self):
        self.assertEqual(pronounce_number(math.inf, lang="ru"), INF_WORD)
        self.assertEqual(pronounce_number(-math.inf, lang="ru"), "минус " + INF_WORD)

    def test_small_numbers_unchanged(self):
        self.assertEqual(pronounce_number(5, lang="ru"), "пять")
        self.assertEqual(pronounce_number(-3.5, lang="ru"), "минус три целых пять десятых")

    def test_rounds_not_truncates(self):
        self.assertEqual(pronounce_number(3.14159, "ru", places=4),
                         "три целых тысяча четыреста шестнадцать десятитысячных")

    def test_rounding_carries_into_integer(self):
        self.assertEqual(pronounce_number(0.999999, "ru", places=2), "один")

    def test_value_below_the_quantum_keeps_its_digit(self):
        self.assertEqual(pronounce_number(-0.004, "ru", places=2), "минус ноль целых четыре тысячных")

    def test_other_backend_no_false_infinity(self):
        # a sibling backend that falls back to a raw digit string must also
        # never emit an infinity word for a finite value
        for x in [1e120, 1e200, 1e306]:
            r = pronounce_number(x, "de")
            self.assertTrue(r)
            self.assertNotIn("unendlich", r)


class TestRussianBareThousandAfterScale(unittest.TestCase):
    """A bare "тысяча" (one thousand) following a larger scale must open a new
    additive group, not multiply the larger scale by itself."""

    def test_million_plus_bare_thousand(self):
        self.assertEqual(extract_number("миллион тысяча пятьсот", lang="ru"), 1001500)
        self.assertEqual(extract_number("миллион тысяча", lang="ru"), 1001000)
        self.assertEqual(
            extract_number("миллиард миллион тысяча", lang="ru"), 1001001000)

    def test_regular_scale_composition_unchanged(self):
        self.assertEqual(extract_number("сто тысяч", lang="ru"), 100000)
        self.assertEqual(extract_number("двести тысяч пятьсот", lang="ru"), 200500)
        self.assertEqual(
            extract_number("два миллиона триста тысяч", lang="ru"), 2300000)

    def test_round_trip_million_boundary(self):
        for number in [1001710, 4001978, 7001935, -1001710, 1001000,
                       1000001, 1234567]:
            with self.subTest(number=number):
                spoken = pronounce_number(number, lang="ru")
                self.assertEqual(extract_number(spoken, lang="ru"), number)


if __name__ == "__main__":
    unittest.main()
