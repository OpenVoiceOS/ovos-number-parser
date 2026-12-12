import unittest


from ovos_number_parser import pronounce_number


class TestBosnianEleven(unittest.TestCase):
    # Serbo-Croatian "jedànaēst" and "šèsnaēst": https://en.wiktionary.org/wiki/jedanaest,
    # https://en.wiktionary.org/wiki/šesnaest

    def test_eleven_is_jedanaest(self):
        self.assertEqual(pronounce_number(11, "bs"), "jedanaest")
        self.assertEqual(pronounce_number(111, "bs"), "sto jedanaest")

    def test_sixteen_is_sesnaest(self):
        self.assertEqual(pronounce_number(16, "bs"), "šesnaest")
        self.assertEqual(pronounce_number(116, "bs"), "sto šesnaest")

    def test_croatian_eleven_keeps_its_spelling(self):
        self.assertEqual(pronounce_number(11, "hr"), "jedanaest")
        self.assertEqual(pronounce_number(12, "bs"), "dvanaest")
