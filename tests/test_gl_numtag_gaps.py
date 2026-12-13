import unittest

import pytest

from ovos_number_parser import extract_number, pronounce_fraction


class TestGlNumtagGaps(unittest.TestCase):
    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/868")
    def test_a_count_above_one_before_medios_reads_back(self):
        spoken = pronounce_fraction("3/2", "gl")
        self.assertEqual(extract_number(spoken, "gl"), 1.5)

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/868")
    def test_a_hundreds_numerator_before_onceavos_reads_back(self):
        spoken = pronounce_fraction("100/11", "gl")
        self.assertAlmostEqual(extract_number(spoken, "gl"), 100 / 11, delta=0.0005)


if __name__ == "__main__":
    unittest.main()
