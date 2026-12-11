import unittest

import pytest

from ovos_number_parser import pronounce_number, pronounce_ordinal


class TestAzNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/807")
    def test_ten_to_the_18_has_a_word(self):
        self.assertEqual(pronounce_number(10 ** 18, "az"), "bir kvintilyon")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/807")
    def test_ten_to_the_18_has_an_ordinal(self):
        self.assertEqual(pronounce_ordinal(10 ** 18, "az"), "bir kvintilyonuncu")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/804")
    def test_decimal_has_a_source(self):
        self.assertEqual(pronounce_number(2.5, "az"), "iki tam onda beş")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/805")
    def test_scientific_form(self):
        self.assertIn("vurulsun on üstü", pronounce_number(1500000, "az", scientific=True))

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/805")
    def test_scientific_keeps_the_mantissa_of_a_small_value(self):
        self.assertEqual(pronounce_number(0.00015, "az", scientific=True),
                         "bir tam beş vurulsun on üstü mənfi dörd")


class TestAzWritesBelowTenToThe18(unittest.TestCase):
    """Cardinals and ordinals up to 999999999999999999, spelt by hand from the digit groups."""

    def test_cardinal_with_hundred_before_a_scale_word(self):
        self.assertEqual(
            pronounce_number(9694130896505, "az"),
            "doqquz trilyon altı yüz doxsan dörd milyard yüz otuz milyon səkkiz yüz doxsan altı min beş yüz beş")

    def test_altmis_keeps_its_spelling(self):
        self.assertEqual(
            pronounce_number(6977541869973, "az"),
            "altı trilyon doqquz yüz yetmiş yeddi milyard beş yüz qırx bir milyon "
            "səkkiz yüz altmış doqquz min doqquz yüz yetmiş üç")

    def test_sixteen_digits_are_not_rounded(self):
        self.assertEqual(
            pronounce_number(1234567890123456, "az"),
            "bir katrilyon iki yüz otuz dörd trilyon beş yüz altmış yeddi milyard "
            "səkkiz yüz doxsan milyon yüz iyirmi üç min dörd yüz əlli altı")

    def test_ordinal_of_a_scale_word(self):
        self.assertEqual(pronounce_ordinal(10 ** 12, "az"), "bir trilyonuncu")
        self.assertEqual(pronounce_ordinal(10 ** 15, "az"), "bir katrilyonuncu")

    def test_ordinal_takes_the_suffix_on_the_last_word(self):
        self.assertEqual(
            pronounce_ordinal(1234567890123456, "az"),
            "bir katrilyon iki yüz otuz dörd trilyon beş yüz altmış yeddi milyard "
            "səkkiz yüz doxsan milyon yüz iyirmi üç min dörd yüz əlli altıncı")

    def test_largest_value(self):
        spoken = "doqquz yüz doxsan doqquz katrilyon doqquz yüz doxsan doqquz trilyon " \
                 "doqquz yüz doxsan doqquz milyard doqquz yüz doxsan doqquz milyon " \
                 "doqquz yüz doxsan doqquz min doqquz yüz doxsan doqquz"
        self.assertEqual(pronounce_number(10 ** 18 - 1, "az"), spoken)
        self.assertEqual(pronounce_ordinal(10 ** 18 - 1, "az"), spoken + "uncu")


if __name__ == "__main__":
    unittest.main()
