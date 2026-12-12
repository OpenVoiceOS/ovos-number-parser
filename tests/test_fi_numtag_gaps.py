import re
import unittest

import pytest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal

REFUSED_PART_WORDS = (21, 22, 101, 231, 999, 10 ** 4, 10 ** 5)


class TestFiNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/823")
    def test_part_word_is_not_cardinal_and_ordinal(self):
        fallbacks = [pronounce_fraction(f"1/{d}", "fi") == "yksi " + pronounce_ordinal(d, "fi")
                     for d in REFUSED_PART_WORDS]
        self.assertFalse(any(fallbacks), fallbacks)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/824")
    def test_even_half_is_not_an_ordinal(self):
        fallbacks = [pronounce_fraction(f"{n}/2", "fi") == f"{pronounce_number(n, 'fi')} {pronounce_ordinal(2, 'fi')}"
                     for n in (2, 4, 200)]
        self.assertFalse(any(fallbacks), fallbacks)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/825")
    def test_cardinal_of_ten_to_the_18_is_words(self):
        self.assertIsNone(re.search(r"\d", pronounce_number(10 ** 18, "fi")))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/825")
    def test_ordinal_of_ten_to_the_18_does_not_raise(self):
        self.assertIsInstance(pronounce_ordinal(10 ** 18, "fi"), str)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/825")
    def test_scientific_form(self):
        self.assertNotEqual(pronounce_number(1500000, "fi", scientific=True),
                            pronounce_number(1500000, "fi"))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/825")
    def test_tiny_float_has_no_run_of_zero_words(self):
        self.assertLess(pronounce_number(1.5e-25, "fi").count("nolla"), 5)


class TestFiRefusedOrdinals(unittest.TestCase):
    """numtag writes no ordinal of a fraction and none below 10**18 - 1 beyond its maximum."""

    def test_fractional_ordinals_raise(self):
        for number in (0.5, 3.14, 1e-10, 1.999999995):
            with self.subTest(number=number), self.assertRaises(NotImplementedError):
                pronounce_ordinal(number, "fi")


class TestFiOrdinalFlag(unittest.TestCase):
    def test_negative_whole_value_is_minus_and_the_ordinal(self):
        self.assertEqual(pronounce_number(-2, "fi", ordinals=True), "miinus toinen")

    def test_fractional_value_reads_as_a_cardinal(self):
        self.assertEqual(pronounce_number(3.5, "fi", ordinals=True), "kolme pilkku viisi")


class TestFiWritesWithNumtag(unittest.TestCase):
    def test_halves(self):
        # Kotus: "puolitoista", "kaksi ja puoli senttimetriä"
        self.assertEqual(pronounce_fraction("3/2", "fi"), "puolitoista")
        self.assertEqual(pronounce_fraction("5/2", "fi"), "kaksi ja puoli")
        self.assertEqual(pronounce_fraction("9/2", "fi"), "neljä ja puoli")

    def test_one_word_part_words(self):
        self.assertEqual(pronounce_fraction("1/11", "fi"), "yksi yhdestoistaosa")
        self.assertEqual(pronounce_fraction("1/20", "fi"), "yksi kahdeskymmenesosa")
        self.assertEqual(pronounce_fraction("1/99", "fi"), "yksi yhdeksäskymmenesyhdeksäsosa")
        self.assertEqual(pronounce_fraction("1/1000000", "fi"), "yksi miljoonasosa")

    def test_thousands_stand_apart_from_the_rest(self):
        # Kotus prints «kaksikymmentäyhdeksäntuhatta sataviisikymmentäkolmeen»; numtag#822
        self.assertEqual(pronounce_number(1001, "fi"), "tuhat yksi")
        self.assertEqual(pronounce_ordinal(1001, "fi"), "tuhannes ensimmäinen")

    def test_compound_multiplier_of_a_scale_ordinal(self):
        # Wikipedia prints «kolmaskymmeneskahdes miljoonas»; numtag lists «ensimmäinentuhannes» second
        self.assertEqual(pronounce_ordinal(21000, "fi"), "kahdeskymmenesyhdestuhannes")
        self.assertEqual(pronounce_ordinal(2000000, "fi"), "kahdes miljoonas")

    def test_ordinal_zero_and_largest_values(self):
        self.assertEqual(pronounce_ordinal(0, "fi"), "nollas")
        self.assertIsNone(re.search(r"\d", pronounce_number(10 ** 18 - 1, "fi")))
        self.assertIsNone(re.search(r"\d", pronounce_ordinal(10 ** 18 - 1, "fi")))

    def test_negative_ordinal(self):
        self.assertEqual(pronounce_ordinal(-3, "fi"), "miinus kolmas")


if __name__ == "__main__":
    unittest.main()
