import unittest

import pytest

from ovos_number_parser import (extract_number, pronounce_fraction,
                                pronounce_number, pronounce_ordinal)
from ovos_number_parser.util import GrammaticalGender


class TestElNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/862")
    def test_a_millionth_has_a_part_word(self):
        self.assertEqual(pronounce_fraction("1/1000000", "el"), "ένα εκατομμυριοστό")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/860")
    def test_a_compound_part_word_reads_back(self):
        spoken = pronounce_fraction("2/13", "el")
        self.assertAlmostEqual(extract_number(spoken, "el"), 2 / 13, delta=0.0005)


class TestElWritesWithNumtag(unittest.TestCase):
    def test_a_hundred_before_a_unit_is_hekaton(self):
        self.assertEqual(pronounce_number(101, "el"), "εκατόν ένα")
        self.assertEqual(pronounce_number(199, "el"), "εκατόν ενενήντα εννέα")

    def test_trillion_and_thousand_trillions(self):
        self.assertEqual(pronounce_number(10 ** 12, "el"), "ένα τρισεκατομμύριο")
        self.assertEqual(pronounce_number(1500 * 10 ** 12, "el"), "χίλια πεντακόσια τρισεκατομμύρια")
        for number in (10 ** 12, 10 ** 15, 1500 * 10 ** 12):
            with self.subTest(number=number):
                self.assertEqual(extract_number(pronounce_number(number, "el"), "el"), number)

    def test_a_bare_number_is_neuter(self):
        self.assertEqual(pronounce_number(1, "el"), "ένα")
        self.assertEqual(pronounce_number(3, "el"), "τρία")
        self.assertEqual(pronounce_number(1000, "el"), "χίλια")
        self.assertEqual(pronounce_number(1, "el", gender=GrammaticalGender.MASCULINE), "ένας")
        self.assertEqual(pronounce_number(1, "el", gender=GrammaticalGender.FEMININE), "μία")

    def test_negative_ordinals_use_numtag_ogdoo(self):
        for number, spoken in ((-8, "μείον όγδοο"), (-18, "μείον δέκατο όγδοο")):
            for gender in (GrammaticalGender.NEUTRAL, None):
                with self.subTest(number=number, gender=gender):
                    kwargs = {} if gender is None else {"gender": gender}
                    self.assertEqual(pronounce_number(number, "el", ordinals=True, **kwargs), spoken)
            self.assertEqual(pronounce_ordinal(number, "el", gender=GrammaticalGender.NEUTRAL), spoken)
            self.assertEqual(extract_number(spoken, "el", ordinals=True), number)

    def test_every_negative_ordinal_to_1000_reads_back(self):
        for number in range(-1000, 0):
            for gender in GrammaticalGender:
                for spoken in (pronounce_ordinal(number, "el", gender=gender),
                               pronounce_number(number, "el", ordinals=True, gender=gender)):
                    self.assertEqual(extract_number(spoken, "el", ordinals=True), number, spoken)

    def test_ordinals_of_zero_and_of_a_negative(self):
        self.assertEqual(pronounce_ordinal(0, "el"), "μηδενικός")
        self.assertEqual(pronounce_ordinal(-1, "el"), "μείον πρώτος")

    def test_halves_and_thirds_read_back(self):
        self.assertEqual(pronounce_fraction("1/2", "el"), "μισό")
        self.assertAlmostEqual(extract_number(pronounce_fraction("1/3", "el"), "el"), 1 / 3, delta=0.0005)
        self.assertEqual(extract_number(pronounce_fraction("3/4", "el"), "el"), 0.75)


if __name__ == "__main__":
    unittest.main()
