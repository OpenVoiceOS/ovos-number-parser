import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal


class TestCroatianRoundOrdinals(unittest.TestCase):

    def test_a_round_thousand_has_an_ordinal(self):
        # «dvije tisućiti» is SILVER in numtag
        spoken = pronounce_ordinal(2000, "hr")
        self.assertEqual(spoken, "dvije tisućiti")
        self.assertNotEqual(spoken, pronounce_number(2000, "hr"))
