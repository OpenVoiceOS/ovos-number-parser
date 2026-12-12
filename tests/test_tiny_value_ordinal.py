import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal

# the ordinal of zero is not the ordinal of a value below 1e-6
RBNF_ONLY = ("af", "ja", "ko", "vi", "zh", "th")
NUMTAG_WRITER = ("de", "es", "pt", "tr")
TINY = (1e-7, 1e-10, 1e-20, -1e-10)


class TestTinyValueOrdinal(unittest.TestCase):
    def test_no_ordinal_of_a_tiny_value_in_an_rbnf_language(self):
        for lang in RBNF_ONLY:
            for value in TINY:
                with self.subTest(lang=lang, value=value):
                    with self.assertRaises(NotImplementedError):
                        pronounce_ordinal(value, lang)
                    with self.assertRaises(NotImplementedError):
                        pronounce_number(value, lang, ordinals=True)

    def test_ordinal_flag_of_a_tiny_value_in_a_numtag_language_is_not_zeroth(self):
        for lang in NUMTAG_WRITER:
            zeroth = pronounce_ordinal(0, lang)
            for value in TINY:
                with self.subTest(lang=lang, value=value):
                    self.assertNotEqual(pronounce_number(value, lang, ordinals=True).split()[-1], zeroth)
                    with self.assertRaises(NotImplementedError):
                        pronounce_ordinal(value, lang)


if __name__ == "__main__":
    unittest.main()
