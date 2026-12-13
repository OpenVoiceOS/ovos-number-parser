import unittest

import pytest

from ovos_number_parser import extract_number, pronounce_fraction, pronounce_number


class TestNbNnNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/872")
    def test_nb_names_a_number_from_ten_to_the_21(self):
        spoken = pronounce_number(10 ** 21, "nb")
        self.assertFalse(any(c.isdigit() for c in spoken), spoken)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/872")
    def test_nn_names_a_number_from_ten_to_the_21(self):
        spoken = pronounce_number(10 ** 21, "nn")
        self.assertFalse(any(c.isdigit() for c in spoken), spoken)

    def test_a_fraction_over_one_reads_back_as_the_whole_number(self):
        # numtag#865: numtag has no spelling; the dispatcher speaks the whole number
        for lang in ("nb", "nn"):
            for fraction, value in (("1/1", 1), ("2/1", 2), ("5/1", 5)):
                with self.subTest(lang=lang, fraction=fraction):
                    self.assertEqual(extract_number(pronounce_fraction(fraction, lang), lang), value)


if __name__ == "__main__":
    unittest.main()
