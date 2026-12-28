import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal


class TestOrdinalWithoutRule(unittest.TestCase):
    def test_negative_and_fractional_ordinals_have_no_spoken_form(self):
        for value in (-1, 1.5):
            with self.subTest(value=value):
                with self.assertRaisesRegex(NotImplementedError,
                                            f"'fy' has no spoken ordinal for {value}"):
                    pronounce_ordinal(value, "fy")

    def test_a_cardinal_past_the_maximum_is_out_of_range(self):
        with self.assertRaisesRegex(NotImplementedError, "the value is out of range"):
            pronounce_number(10 ** 20, "bn")


if __name__ == "__main__":
    unittest.main()
