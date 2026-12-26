import unittest

import pytest

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestBgNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/758")
    def test_thousand_ordinal_is_one_word(self):
        self.assertEqual(pronounce_ordinal(2000, "bg"), "двехиляден")

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/759")
    def test_decimal_digits_keep_one_form(self):
        self.assertEqual(
            pronounce_number(3.142, "bg", places=3, gender=GrammaticalGender.FEMININE),
            "три цяло и едно четири две")


if __name__ == "__main__":
    unittest.main()
