"""Each language that numtag reads or writes is used here, or an exception below says why not."""
import unittest

from numtag import languages, writer_languages

from ovos_number_parser.numtag_readers import NUMTAG_LANGS
from ovos_number_parser.numtag_writers import NUMTAG_WRITERS

LECTS = dict.fromkeys(("acw", "aeb", "afb", "apc", "arq", "ars", "ary", "arz"),
                      "an Arabic variety: it reads as ar, and numbers_ar.py speaks it")

#: a lexicon that reads and is not in NUMTAG_LANGS: the reason
NOT_READ = {
    **LECTS,
    "ko": "TigreGotico/numtag#982: «만 이십 세» (a full 20 years) reads 10020",
    "lv": "TigreGotico/numtag#979: «divi ar pusi» (two and a half) reads 2",
    "sw": "TigreGotico/numtag#985: «robo tatu» (three quarters) reads 3",
    "vi": "TigreGotico/numtag#983: «gọi cho ba» (call dad) reads 3",
}

#: a lexicon that writes and is not in NUMTAG_WRITERS: the reason
NOT_WRITTEN = {
    **LECTS,
    "ar": "numbers_ar.py speaks it",
    **dict.fromkeys(("an", "kab", "mwl", "nl"), "a module of this package speaks it"),
    **dict.fromkeys(("af", "am", "cy", "eo", "fil", "ga", "hy", "ja", "ka", "kk", "km", "ko", "lo", "lv", "mt", "my",
                     "sq", "sr", "sw", "th", "vi", "zh"), "unicode-rbnf speaks it: OpenVoiceOS/ovos-number-parser#748"),
}


def codes(tags):
    """The language codes of ``tags``: "pt-BR" is "pt"."""
    return {tag.partition("-")[0] for tag in tags}


class TestNumtagCoverage(unittest.TestCase):

    def test_each_lexicon_that_reads_is_routed_or_has_a_reason(self):
        self.assertEqual(codes(languages()) - NUMTAG_LANGS, set(NOT_READ))

    def test_each_lexicon_that_writes_is_used_or_has_a_reason(self):
        self.assertEqual(codes(writer_languages()) - NUMTAG_WRITERS, set(NOT_WRITTEN))

    def test_numtag_has_each_language_of_this_package(self):
        self.assertEqual(NUMTAG_LANGS - codes(languages()), set())
        self.assertEqual(NUMTAG_WRITERS - codes(writer_languages()), set())


if __name__ == "__main__":
    unittest.main()
