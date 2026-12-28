"""Ordinals of long numbers read in words or decline with a named error."""
import unittest

from ovos_number_parser import extract_number, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import Scale

LANGS = ("et", "fi", "sv", "nb", "nn", "hu", "da", "de", "nl", "fy")

# (language, first number whose ordinal is not read in words)
LIMIT = {
    "et": 10 ** 18,  # numtag has no word from 10^18
    "fi": 10 ** 18,  # numtag stops before «triljoona»
    "sv": 10 ** 24,  # «triljard» is the last scale word of numtag
    "nb": 10 ** 24,  # «trilliard» is the last scale word of numtag
    "nn": 10 ** 24,  # «trilliard» is the last scale word of numtag
    "hu": 10 ** 18,  # numtag stops before «trillió» (numtag#810)
    "da": 10 ** 24,  # «trilliard» is the last scale word of numtag
    "de": 10 ** 24,
    "nl": 10 ** 24,
    "fy": 10 ** 18,  # numtag stops at 10**18 - 1
}

# the ordinals of 10 ** 21 follow «miljardte» and «milliardte»; no dictionary entry prints them
ROWS = {
    "sv": [
        (10 ** 9, "miljardte"),
        (10 ** 12, "biljonte"),
        (10 ** 15, "biljardte"),
        (10 ** 18, "triljonte"),
        (10 ** 9 + 7, "en miljard sjunde"),
        (10 ** 12 + 7, "en biljon sjunde"),
        (2 * 10 ** 21, "två triljardte"),
        (10 ** 21 + 7, "en triljard sjunde"),
    ],
    "da": [
        (2 * 10 ** 21, "to trilliardte"),
        (10 ** 21 + 7, "en trilliard og syvende"),
    ],
    "nb": [
        (10 ** 9, "en milliardte"),
        (2 * 10 ** 9, "to milliardte"),
        (10 ** 12, "en billionte"),
        (10 ** 15, "en billiardte"),
        (10 ** 18, "en trillionte"),
        (10 ** 21, "en trilliardte"),
        (10 ** 9 + 7, "en milliard sjuende"),
        (10 ** 12 + 3, "en billion tredje"),
        (1010000001, "en milliard ti millioner første"),
        (1200000007, "en milliard to hundre millioner sjuende"),
        (2100000000, "to milliarder hundre millionte"),
        (1010000000, "en milliard ti millionte"),
    ],
    "nn": [
        (10 ** 9, "milliardte"),
        (2 * 10 ** 9, "to milliardte"),
        (10 ** 12, "billionte"),
        (10 ** 18, "trillionte"),
        (10 ** 21, "trilliardte"),
        (10 ** 9 + 7, "ein milliard sjuande"),
        (2100000000, "to milliardar hundre millionte"),
    ],
    "fi": [
        (10 ** 9, "miljardis"),
        (2 * 10 ** 9, "kahdes miljardis"),
        (10 ** 9 + 7, "miljardis seitsemäs"),
        (1500000000, "miljardis viidessadas miljoonas"),
        (10 ** 12, "biljoonas"),
        (3 * 10 ** 12, "kolmas biljoonas"),
        (10 ** 12 + 7, "biljoonas seitsemäs"),
    ],
    "hu": [
        (10 ** 9, "egymilliárdodik"),
        (2 * 10 ** 9, "kétmilliárdodik"),
        (10 ** 12, "egybilliomodik"),
        (10 ** 15, "egybilliárdodik"),
        (10 ** 9 + 7, "egymilliárd-hetedik"),
    ],
    "et": [
        (10 ** 6, "miljones"),
        (2 * 10 ** 6, "kahe miljones"),
        (10 ** 9, "miljardes"),
        (10 ** 6 + 7, "miljoni seitsmes"),
        (10 ** 9 + 7, "miljardi seitsmes"),
        (3002003, "kolme miljoni kahe tuhande kolmas"),
        (15 * 10 ** 6, "viieteistkümne miljones"),
        (2003, "kahe tuhande kolmas"),
        (21000, "kahekümne ühe tuhandes"),
        (110000, "saja kümne tuhandes"),
        (10000, "kümne tuhandes"),
        (10 ** 7, "kümne miljones"),
        (5010000, "viie miljoni kümne tuhandes"),
        (10 ** 10, "kümne miljardes"),
    ],
}

# The word of et for 10^12 depends on the scale: «biljon» is the one of the long scale.
ET_LONG_SCALE = [
    (10 ** 12, "biljones"),
    (10 ** 12 + 7, "biljoni seitsmes"),
    (10 ** 13, "kümne biljones"),
]


class TestOrdinalLongNumbers(unittest.TestCase):
    def test_rows(self):
        for lang, rows in ROWS.items():
            for number, expected in rows:
                with self.subTest(lang=lang, number=number):
                    self.assertEqual(pronounce_ordinal(number, lang), expected)

    def test_estonian_rows_of_the_long_scale(self):
        for number, expected in ET_LONG_SCALE:
            with self.subTest(number=number):
                self.assertEqual(pronounce_ordinal(number, "et", scale=Scale.LONG), expected)

    def test_a_count_of_one_before_the_last_scale_word_reads_back(self):
        for lang in ("sv", "da", "nb", "nn"):
            for number in (3001 * 10 ** 6, 3001 * 10 ** 12, 3001 * 10 ** 18):
                with self.subTest(lang=lang, number=number):
                    self.assertEqual(extract_number(pronounce_ordinal(number, lang), lang, ordinals=True), number)

    def test_words_below_the_limit_and_named_error_from_it(self):
        for lang in LANGS:
            limit = LIMIT[lang]
            for digits in range(1, 31):
                number = 10 ** (digits - 1) + 7
                with self.subTest(lang=lang, digits=digits):
                    if number >= limit:
                        with self.assertRaises(NotImplementedError):
                            pronounce_ordinal(number, lang)
                    else:
                        spoken = pronounce_ordinal(number, lang)
                        self.assertIsInstance(spoken, str)
                        self.assertFalse(any(c.isdigit() for c in spoken),
                                         spoken)

    def test_no_error_below_the_limit_for_round_counts(self):
        for lang in LANGS:
            for exponent in range(3, 31):
                for count in (1, 2, 9, 10, 11, 20, 100):
                    number = count * 10 ** exponent
                    if number >= LIMIT[lang]:
                        continue
                    with self.subTest(lang=lang, number=number):
                        spoken = pronounce_ordinal(number, lang)
                        self.assertFalse(any(c.isdigit() for c in spoken),
                                         spoken)

    def test_limit_is_where_the_cardinal_writer_stops(self):
        # the cardinal writer reads the digits back, or in scientific form
        scientific = {"sv": "gånger", "da": "gange", "de": "mal", "nl": "maal"}
        for lang in LANGS:
            limit = LIMIT[lang]
            with self.subTest(lang=lang):
                below = pronounce_number(limit - 1, lang)
                self.assertFalse(any(c.isdigit() for c in below), below)
                if lang in ("fy", "nb"):  # numtag stops below the limit; unicode-rbnf has no Frisian or nb rule set
                    with self.assertRaises(NotImplementedError):
                        pronounce_number(limit, lang)
                    continue
                at = pronounce_number(limit, lang)
                if lang in scientific:
                    self.assertIn(scientific[lang], at)
                elif lang in ("hu", "et", "fi", "nn"):
                    self.assertEqual(at, f"{limit:,}")
                else:
                    self.assertEqual(at, str(limit))

    def test_ordinals_flag_matches(self):
        for lang in ("et", "fi"):
            for number in (10 ** 9 + 7, 10 ** 12):
                with self.subTest(lang=lang, number=number):
                    self.assertEqual(
                        pronounce_number(number, lang, ordinals=True),
                        pronounce_ordinal(number, lang))


if __name__ == "__main__":
    unittest.main()
