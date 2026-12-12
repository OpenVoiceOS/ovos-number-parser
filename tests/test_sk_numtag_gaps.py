import unittest

import pytest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal


class TestSkNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/799")
    def test_scientific_form(self):
        self.assertIn("krát desať", pronounce_number(1500000, "sk", scientific=True))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/800")
    def test_trilion(self):
        self.assertEqual(pronounce_number(10 ** 18, "sk"), "jeden trilión")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/801")
    def test_part_word_past_ten(self):
        self.assertEqual(pronounce_fraction("1/11", "sk"), "jedenástina")
        self.assertEqual(pronounce_fraction("13/17", "sk"), "trinásť sedemnástín")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/801")
    def test_improper_half(self):
        self.assertEqual(pronounce_fraction("5/2", "sk"), "dve a polovica")


    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/802")
    def test_count_before_scale_ordinal_is_one_word(self):
        self.assertEqual(pronounce_ordinal(2000000, "sk"), "dvojmiliónty")


if __name__ == "__main__":
    unittest.main()
