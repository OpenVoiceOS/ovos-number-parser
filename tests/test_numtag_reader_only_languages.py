"""The languages that read through numtag and have no writer module of their own.

Each row is a sentence of the numtag gold set of its language
(``tests/gold/<lang>.jsonl`` in the numtag repository), with the value and
the character span of that row. The digits text is the sentence with the
span replaced by the value.
"""
import unittest

from ovos_number_parser import (extract_number, extract_number_spans,
                                is_fractional, is_ordinal, numbers_to_digits,
                                numtag_readers, pronounce_number,
                                pronounce_ordinal)

#: language, sentence, value, span of the number, sentence in digits
ROWS = [
    ("bn", "ক্লাসে একুশ ছাত্র আছে।", 21, (7, 11), "ক্লাসে 21 ছাত্র আছে।"),
    ("eo", "En la urbo loĝas tridek homoj.", 30, (17, 23), "En la urbo loĝas 30 homoj."),
    ("hi", "वह इक्कीस साल का है।", 21, (3, 9), "वह 21 साल का है।"),
    ("ja", "この町には四十五人が住んでいます。", 45, (5, 8), "この町には45人が住んでいます。"),
    ("lt", "Mokytojas patikrino trisdešimt darbų.", 30, (20, 30), "Mokytojas patikrino 30 darbų."),
    ("mt", "Ommi għandha tletin sena.", 30, (13, 19), "Ommi għandha 30 sena."),
    ("mwr", "उणरै कनै दो सो बावन रिपिया है।", 252, (9, 19), "उणरै कनै 252 रिपिया है।"),
    ("ne", "यसको मूल्य पच्चिस रुपैयाँ हो।", 25, (11, 17), "यसको मूल्य 25 रुपैयाँ हो।"),
    ("sq", "Në sallë ishin tridhjetë persona.", 30, (15, 24), "Në sallë ishin 30 persona."),
    ("sr", "Mesec ima trideset dana.", 30, (10, 18), "Mesec ima 30 dana."),
    ("zh", "今年公司卖出二百四十七台电脑。", 247, (6, 11), "今年公司卖出247台电脑。"),
]

LANGS = frozenset({"bn", "eo", "hi", "ja", "lt", "mt", "mwr", "ne", "sq", "sr", "zh"})


class TestReaderOnlyLanguages(unittest.TestCase):

    def test_numtag_reads_these_languages(self):
        self.assertLessEqual(LANGS, numtag_readers.NUMTAG_LANGS)
        self.assertEqual(len(numtag_readers.NUMTAG_LANGS), 51)

    def test_extract_number(self):
        self.assertEqual({row[0] for row in ROWS}, LANGS)
        for lang, text, value, _, _ in ROWS:
            with self.subTest(lang=lang):
                self.assertEqual(extract_number(text, lang), value)

    def test_extract_number_spans(self):
        for lang, text, value, (start, end), _ in ROWS:
            with self.subTest(lang=lang):
                (span,) = extract_number_spans(text, lang)
                self.assertEqual((span.start, span.end, span.value), (start, end, value))
                self.assertEqual(span.surface, text[start:end])

    def test_numbers_to_digits(self):
        for lang, text, _, _, digits in ROWS:
            with self.subTest(lang=lang):
                self.assertEqual(numbers_to_digits(text, lang), digits)

    def test_a_whole_sentence_is_no_fraction_and_no_ordinal(self):
        for lang, text, _, _, _ in ROWS:
            with self.subTest(lang=lang):
                self.assertIs(is_fractional(text, lang), False)
                self.assertIs(is_ordinal(text, lang), False)


#: language, value, cardinal or ordinal, spoken form: each word is a numtag
#: lexicon entry; the comment names the source of its ``source`` field
SPOKEN = [
    ("bn", 21, False, "একুশ"),
    # a decimal reads digit by digit, as unicode-rbnf read Nepali: 3.14 is three, the mark, one, four
    ("ne", 3.14, False, "तिन दशमलव एक चार"),
    ("bn", 3.14, False, "তিন দশমিক এক চার"),
    ("bn", 7, False, "সাত"),  # en.wiktionary "Appendix:Bengali numerals", row 7
    ("bn", 15, False, "পনেরো"),  # en.wiktionary "Appendix:Bengali numerals", row 15
    ("bn", 40, False, "চল্লিশ"),  # en.wiktionary "Appendix:Bengali numerals", row 40
    ("bn", 100, False, "একশো"),  # CLDR common/rbnf/bn.xml "100: <<শো[ >>];"
    ("bn", 7, True, "সপ্তম"),  # en.wiktionary "Appendix:Bengali numerals", row 7
    ("mwr", 21, False, "इक्कीस"),  # Bahal 1964, §5.2.1: "21. इक्कीस"
    ("mwr", 7, False, "सात"),  # Bahal 1964, §5.2.1: "7. सात"
    ("mwr", 15, False, "पन्दरे"),  # Bahal 1964, §5.2.1: "15. पन्दरे"
    ("mwr", 40, False, "चालीस"),  # Bahal 1964, §5.2.1: "40. चालीस"
    ("mwr", 7, True, "सातमौ"),  # Bahal 1964, §5.2.3: cardinal + -मौ
    ("mwr", 40, True, "चालीसमौ"),  # Bahal 1964, §5.2.3: cardinal + -मौ
    ("ne", 7, False, "सात"),  # CLDR 47 RBNF ne, line 33: "7: सात;"
    ("ne", 15, False, "पन्ध्र"),  # CLDR 47 RBNF ne, line 41: "15: पन्ध्र;"
    ("ne", 40, False, "चालिस"),  # CLDR 47 RBNF ne, line 66: "40: चालिस;"
    ("ne", 7, True, "सातौँ"),  # CLDR 47 RBNF ne, line 155: "7: सातौँ;"
    ("ne", 15, True, "पन्ध्रौँ"),  # CLDR 47 RBNF ne, line 161: cardinal + ौँ
]


class TestNumtagWriters(unittest.TestCase):

    def test_numtag_speaks_bn_mwr_and_ne(self):
        for lang, value, ordinal, spoken in SPOKEN:
            with self.subTest(lang=lang, value=value, ordinal=ordinal):
                speak = pronounce_ordinal if ordinal else pronounce_number
                self.assertEqual(speak(value, lang), spoken)

    def test_a_value_past_the_numtag_maximum_still_raises(self):
        for lang in ("bn", "mwr"):
            with self.subTest(lang=lang):
                with self.assertRaisesRegex(NotImplementedError,
                                            f"Unsupported language: '{lang}'"):
                    pronounce_number(10 ** 20, lang)

    def test_unicode_rbnf_still_speaks_esperanto(self):
        # dudek unu: 2 x 10 + 1 (PMEG 23.1.1)
        self.assertEqual(pronounce_number(21, "eo"), "dudek unu")


if __name__ == "__main__":
    unittest.main()
