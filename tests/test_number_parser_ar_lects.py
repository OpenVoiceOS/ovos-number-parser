"""Cardinals in the words an Arabic lect uses, keyed by its ISO 639-3 code.

The Hijazi (acw) forms are the Arabic column of Margaret K. Omar, "Saudi Arabic
Basic Course: Urban Hijazi Dialect" (FSI, 1975), p. 59 (1-12) and p. 68
(13-200). The literary hundreds are two words: Makkah Arabic Language Academy
fatwa 23, after the Cairo Academy (1963): «ثلاث مئة بدلاً من ثلاث مائة، ومن ثلاثمائة».
The minus word is CLDR RBNF common/rbnf/ar.xml (cldrVersion 50): "-x: ناقص >>;".
"""
import unittest

from ovos_number_parser import extract_number, pronounce_number

LECTS = ("acw", "afb", "arz", "ars", "apc", "ajp", "ary", "aeb", "arq")


class TestArabicLectCardinals(unittest.TestCase):
    def test_a_lect_says_a_teen_its_own_way(self):
        self.assertEqual(pronounce_number(15, lang="ar"), "خمسة عشر")
        self.assertEqual(pronounce_number(15, lang="acw"), "خمستعش")  # Omar p. 68
        self.assertEqual(pronounce_number(15, lang="afb"), "خمسطعش")
        self.assertEqual(pronounce_number(15, lang="arz"), "خمستاشر")

    def test_the_lects_do_not_all_say_it_alike(self):
        """A table earns its place by differing from the others, not only from the
        literary form."""
        said = {code: pronounce_number(12, lang=code) for code in ("ar", "acw", "afb", "arz")}
        self.assertEqual(len(set(said.values())), 4, said)

    def test_a_word_inside_a_composed_number_is_replaced_and_the_rest_is_not(self):
        self.assertEqual(pronounce_number(2018, lang="ar"), "ألفان وثمانية عشر")
        self.assertEqual(pronounce_number(2018, lang="acw"), "ألفين وثمنتعش")  # Omar p. 68
        self.assertEqual(pronounce_number(350, lang="afb"), "ثلاثمية وخمسين")

    def test_a_lect_with_no_lexicon_keeps_the_literary_words(self):
        """Mesopotamian has no lexicon because no source has been read for it. It still
        takes the oblique register every spoken lect takes."""
        self.assertEqual(pronounce_number(15, lang="acm"), "خمسة عشر")
        self.assertEqual(pronounce_number(350, lang="acm"), "ثلاث مئة وخمسين")

    def test_the_literary_codes_are_untouched(self):
        for code in ("ar", "arb"):
            self.assertEqual(pronounce_number(15, lang=code), "خمسة عشر")
            self.assertEqual(pronounce_number(350, lang=code), "ثلاث مئة وخمسون")

    def test_a_lect_code_in_any_spelling_picks_the_lect(self):
        for code in ("acw", "ACW", "acw-x-anything"):
            self.assertEqual(pronounce_number(13, lang=code), "ثلثعش", code)  # Omar p. 68
        for code in ("ar", "arb", "acm", "ar-EG", "ar-SA"):
            self.assertEqual(pronounce_number(13, lang=code), "ثلاثة عشر", code)

    def test_a_negative_number_keeps_the_lects_words(self):
        self.assertEqual(pronounce_number(-15, lang="acw"), "ناقص خمستعش")

    def test_ordinals_are_untouched_by_a_lect(self):
        """The tables hold cardinals; an ordinal has no entry and must not be rewritten."""
        for code in ("ar", "acw", "afb", "arz"):
            self.assertEqual(pronounce_number(15, lang=code, ordinals=True), "الخامس عشر")

    def test_every_number_a_lect_says_reads_back(self):
        """A library that says a word and then cannot read it back is two libraries."""
        values = list(range(2101)) + [12000, 13500, 100000, 350000, 1000000, 2500000]
        for code in LECTS:
            for value in values:
                with self.subTest(code=code, value=value):
                    spoken = pronounce_number(value, lang=code)
                    self.assertEqual(extract_number(spoken, lang=code), value, spoken)

    def test_a_whole_composed_number_reads_back_too(self):
        for code in ("acw", "afb", "arz", "apc"):
            with self.subTest(code=code):
                for value in (12, 15, 18, 350, 2018):
                    with self.subTest(value=value):
                        spoken = pronounce_number(value, lang=code)
                        self.assertEqual(extract_number(spoken, lang=code), value,
                                     f"{code} {value} {spoken}")


if __name__ == "__main__":
    unittest.main()
