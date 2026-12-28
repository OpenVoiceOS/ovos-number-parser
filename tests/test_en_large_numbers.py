import math
import unittest

import pytest

from ovos_number_parser import extract_number, pronounce_number


def pronounce_number_en(number, places=2, **kwargs):
    return pronounce_number(number, "en", places=places, **kwargs)

# magnitudes spanning the named short-scale range and beyond, including exact
# Python ints (whose str() carries no "e") and values past the float ceiling
FINITE_SWEEP = [
    1e33, 1e66, 1e100, 1e120, 1e123, 1e126, 1e150, 1e200, 1e303, 1e306,
    1.7e308, 10 ** 123, 10 ** 126, 10 ** 150, 10 ** 200, 10 ** 306, 10 ** 320,
    10 ** 400, 2 ** 1024, 10 ** 500,
]


class TestEnglishLargeNumbers(unittest.TestCase):
    def test_finite_never_empty(self):
        for x in FINITE_SWEEP:
            self.assertTrue(pronounce_number_en(x), f"empty for {x!r}")

    def test_finite_never_infinity(self):
        for x in FINITE_SWEEP:
            self.assertNotIn("infinity", pronounce_number_en(x),
                             f"false infinity for {x!r}")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/869")
    def test_named_scale_gap_filled(self):
        self.assertEqual(pronounce_number_en(1e126), "one unquadragintillion")
        self.assertEqual(pronounce_number_en(1e303), "one centillion")

    def test_actual_infinity_still_spoken(self):
        self.assertEqual(pronounce_number_en(math.inf), "infinity")
        self.assertEqual(pronounce_number_en(-math.inf), "negative infinity")

    def test_roundtrip_named_values(self):
        # each name is read back as the exact power of ten it spells
        for exponent in [18, 21, 24, 30]:
            name = pronounce_number_en(float(f"1e{exponent}"))
            self.assertEqual(extract_number(name, lang="en"), 10 ** exponent, name)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/869")
    def test_roundtrip_above_nonillion(self):
        name = pronounce_number_en(1e33)
        self.assertEqual(extract_number(name, lang="en"), 10 ** 33, name)

    def test_arbitrary_precision_int_never_empty(self):
        # Python bigints past the float ceiling must still name, never ""
        for x in [10 ** 400, 2 ** 1024, 10 ** 700]:
            self.assertTrue(pronounce_number_en(x), f"empty for {x!r}")

    def test_rounds_not_truncates(self):
        self.assertEqual(pronounce_number_en(3.14159, places=4),
                         "three point one four one six")
        self.assertEqual(pronounce_number_en(3.14159, places=2),
                         "three point one four")
        self.assertEqual(pronounce_number_en(2.675, places=2),
                         "two point six eight")

    def test_rounding_carries_into_integer(self):
        self.assertEqual(pronounce_number_en(0.999999, places=2), "one")
        self.assertEqual(pronounce_number_en(1.999, places=2), "two")

    def test_value_below_the_quantum_keeps_its_digit(self):
        self.assertEqual(pronounce_number_en(-0.004, places=2), "minus zero point zero zero four")
        # a value that does not round away stays negative and correctly rounded
        self.assertEqual(pronounce_number_en(-0.005, places=2),
                         "minus zero point zero one")


if __name__ == "__main__":
    unittest.main()
