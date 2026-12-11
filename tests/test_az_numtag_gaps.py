import unittest

import pytest

from ovos_number_parser import pronounce_number, pronounce_ordinal


class TestAzNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/803")
    def test_no_bir_before_yuz_past_the_numtag_maximum(self):
        self.assertNotIn("bir yüz", pronounce_number(9694130896505, "az"))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/803")
    def test_altmis_past_the_numtag_maximum(self):
        self.assertIn("altmış", pronounce_number(6977541869973, "az"))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/803")
    def test_ordinal_of_ten_to_the_18(self):
        self.assertIsInstance(pronounce_ordinal(10 ** 18, "az"), str)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/804")
    def test_decimal_has_a_source(self):
        self.assertEqual(pronounce_number(2.5, "az"), "iki tam onda beş")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/805")
    def test_scientific_form(self):
        self.assertIn("vurulsun on üstü", pronounce_number(1500000, "az", scientific=True))


if __name__ == "__main__":
    unittest.main()
