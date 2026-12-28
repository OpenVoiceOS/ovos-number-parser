"""The Unicode RBNF fallback speaks the rule set of the requested gender.

``unicode_rbnf`` returns in ``FormatResult.text`` the output of the shortest
rule set name, so "spellout-ordinal-feminine" won over
"spellout-ordinal-masculine" and every Hindi ordinal came out feminine. The
expected strings are the output of the named rule set, read straight from
``unicode_rbnf``. The Hindi words follow Wiktionary "दूसरा" (Hindi ordinal
"second", an adjective in -ā whose feminine is "दूसरी"). Where the CLDR data
is wrong, the expected words come from Wiktionary: Belarusian "першы",
"другі", "трэці", "чацвёрты", "пяты", Luxembourgish "éischt".
"""
import unittest

from unicode_rbnf import RbnfEngine

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender

M = GrammaticalGender.MASCULINE
F = GrammaticalGender.FEMININE
N = GrammaticalGender.NEUTRAL


#: languages that numtag writes: CLDR RBNF drops the chandrabindu of the
#: Hindi feminine ordinal, which ends in -वीं (Kendriya Hindi Nideshalaya 2016,
#: §3.6.2.3 p. 26)
#: French "vingt et unième" has no hyphens (TLFi "unième": "vingt et unième")
_NUMTAG_ORDINALS = {("hi", F, 21): "इक्कीसवीं",
                    ("fr", M, 21): "vingt et unième",
                    ("fr", F, 21): "vingt et unième"}


def _rbnf(lang, number, ruleset):
    engine = RbnfEngine.for_language(lang)
    return engine.format_number(number, ruleset_names=[ruleset]).text


class TestRbnfFallbackGender(unittest.TestCase):

    def test_hindi_ordinal_literals(self):
        self.assertEqual(pronounce_ordinal(2, "hi", gender=M), "दूसरा")
        self.assertEqual(pronounce_ordinal(2, "hi", gender=F), "दूसरी")
        self.assertEqual(pronounce_ordinal(2, "hi"), "दूसरा")
        self.assertEqual(pronounce_number(2, "hi", ordinals=True), "दूसरा")

    def test_russian_ordinal_literals(self):
        # Russian ordinals decline as adjectives: второй, вторая, второе
        self.assertEqual(pronounce_ordinal(2, "ru", gender=M), "второй")
        self.assertEqual(pronounce_ordinal(2, "ru", gender=F), "вторая")
        self.assertEqual(pronounce_ordinal(2, "ru", gender=N), "второе")

    def test_ordinal_rule_set_by_gender(self):
        for lang in ("hi", "vec", "ru", "fr", "it"):
            for gender, name in ((M, "masculine"), (F, "feminine")):
                ruleset = f"spellout-ordinal-{name}"
                for number in (1, 2, 3, 21):
                    with self.subTest(lang=lang, gender=gender, number=number):
                        expected = _NUMTAG_ORDINALS.get((lang, gender, number)) \
                            or _rbnf(lang, number, ruleset)
                        self.assertEqual(
                            pronounce_ordinal(number, lang, gender=gender), expected)

    def test_cardinal_rule_set_by_gender(self):
        for lang in ("be", "is", "mk", "sr", "lt"):
            for number in (1, 2, 21, 22):
                with self.subTest(lang=lang, number=number):
                    self.assertEqual(
                        pronounce_number(number, lang, gender=F),
                        _rbnf(lang, number, "spellout-cardinal-feminine"))
        for lang in ("be", "is", "mk"):
            with self.subTest(lang=lang, gender=N):
                self.assertEqual(
                    pronounce_number(1, lang, gender=N),
                    _rbnf(lang, 1, "spellout-cardinal-neuter"))

    def test_default_cardinal_keeps_counting_form(self):
        # spellout-numbering is the bare counting form; the masculine set of
        # Maltese is the form before a noun
        self.assertEqual(pronounce_number(2, "mt"),
                         _rbnf("mt", 2, "spellout-numbering"))

    def test_maltese_feminine_keeps_counting_form(self):
        # the CLDR feminine set holds the forms before a noun, and 2 to 10 do
        # not inflect for gender, so the feminine reads like the default
        for number in (3, 10, 11):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "mt", gender=F),
                                 pronounce_number(number, "mt"))
        self.assertEqual(pronounce_number(3, "mt", gender=F), "tlieta")

    def test_maltese_feminine_one(self):
        # Wiktionary "wieħed": the feminine is "waħda"; a count before "elf"
        # keeps "wieħed" (CLDR spellout-cardinal-feminine)
        cases = {
            1: "waħda", 21: "waħda u għoxrin", 101: "mija u waħda",
            1001: "elf u waħda", 100001: "mitt elf u waħda",
            21000: "wieħed u għoxrin elf", 11: "ħdax", 111: "mija u ħdax",
            103: "mija u tlieta",
        }
        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "mt", gender=F),
                                 expected)
        self.assertEqual(pronounce_number(1, "mt"), "wieħed")

    def test_luxembourgish_feminine_ordinal(self):
        # Wiktionary "éischt": masculine éischten, neuter éischt; the feminine
        # after a determiner is éischt (déi éischt Kéier)
        self.assertEqual(pronounce_ordinal(1, "lb", gender=F), "éischt")
        self.assertEqual(pronounce_ordinal(1, "lb", gender=N), "éischt")
        self.assertEqual(pronounce_ordinal(1, "lb", gender=M), "éischten")

    def test_bosnian_teens(self):
        # Wiktionary "jedanaest" (jedànaēst) and "šesnaest" (šèsnaēst),
        # Serbo-Croatian; the CLDR data spells them "jedenaest", "šestnaest"
        cases = {11: "jedanaest", 16: "šesnaest", 111: "sto jedanaest",
                 116: "sto šesnaest", 12: "dvanaest", 15: "petnaest"}
        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "bs"), expected)

    def test_belarusian_ordinals(self):
        # en.wiktionary "Module:number list/data/be" and the declension
        # tables of "першы", "другі", "трэці", "чацвёрты", "пяты",
        # "пяцідзясяты", "двухсоты", "шасцісоты"; the CLDR data spells them
        # "трэйці", "чацьверты", "пяцьдзесятае", "шэсцьдзесяты",
        # "семдзесяты", "дзвухсоты", "шасьцісоты"
        cases = {
            (1, M): "першы", (2, M): "другі", (3, M): "трэці",
            (4, M): "чацвёрты", (5, M): "пяты",
            (1, F): "першая", (2, F): "другая", (3, F): "трэцяя",
            (4, F): "чацвёртая", (5, F): "пятая",
            (1, N): "першае", (2, N): "другое", (3, N): "трэцяе",
            (4, N): "чацвёртае", (5, N): "пятае",
            (23, M): "дваццаць трэці", (23, F): "дваццаць трэцяя",
            (24, N): "дваццаць чацвёртае", (43, F): "сорак трэцяя",
            (104, M): "сто чацвёрты",
            (50, F): "пяцідзясятая", (50, N): "пяцідзясятае",
            (60, M): "шасцідзесяты", (60, F): "шасцідзесятая",
            (60, N): "шасцідзесятае",
            (70, M): "сямідзясяты", (70, F): "сямідзясятая",
            (70, N): "сямідзясятае",
            (200, M): "двухсоты", (200, F): "двухсотая", (200, N): "двухсотае",
            (600, M): "шасцісоты", (600, F): "шасцісотая", (600, N): "шасцісотае",
        }
        for (number, gender), expected in cases.items():
            with self.subTest(number=number, gender=gender):
                self.assertEqual(pronounce_ordinal(number, "be", gender=gender),
                                 expected)
                self.assertEqual(
                    pronounce_number(number, "be", ordinals=True, gender=gender),
                    expected)
        self.assertEqual(pronounce_ordinal(3, "be"), "трэці")

    def test_bosnian_feminine_rule_set_is_not_used(self):
        # the CLDR Bosnian feminine set spells 1 as the noun "jedinica"
        self.assertEqual(pronounce_number(1, "bs", gender=F),
                         _rbnf("bs", 1, "spellout-numbering"))
        self.assertEqual(pronounce_number(1, "bs", gender=N), "jedno")

    def test_language_without_gender_unchanged(self):
        self.assertEqual(pronounce_number(3, "ja", gender=F),
                         _rbnf("ja", 3, "spellout-numbering"))
        self.assertEqual(pronounce_ordinal(3, "ja", gender=F),
                         _rbnf("ja", 3, "spellout-ordinal"))


if __name__ == "__main__":
    unittest.main()
