"""Bulgarian numbers are spoken by numtag.

The sources are in Papers/Languages/Slavic/Bulgarian/. ИБЕ is the Институт за български
език (БАН), Езикови справки «Числителни имена», pages 1 and 2.
"""
import importlib
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


def _unstressed(text):
    """en.wiktionary marks stress with U+0301; the writer does not."""
    return text.replace("́", "")


class TestBulgarianNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_bg")

    def test_short_doublets(self):
        # ИБЕ p. 2 (ibl_ezikovi_spravki_chislitelni_p2.txt): «Официалният правописен речник препоръчва
        # употребата на по-кратката форма: шестнайсет.»
        self.assertEqual(pronounce_number(16, "bg"), "шестнайсет")
        # ИБЕ p. 1 (ibl_ezikovi_spravki_chislitelni_p1.txt): «Официалният правописен речник (2012 г.)
        # посочва като препоръчителен по-краткия вариант шейсет.»
        self.assertEqual(pronounce_number(60, "bg"), "шейсет")

    def test_ordinals(self):
        # ИБЕ p. 2: «1. (първи), 2. (втори), 3. (трети), 4. (четвърти), 5. (пети), 20. (двайсети),
        # 36. (трийсет и шести)»
        for number, spoken in [(1, "първи"), (2, "втори"), (3, "трети"), (4, "четвърти"), (5, "пети"),
                               (20, "двайсети"), (36, "трийсет и шести")]:
            with self.subTest(number=number):
                self.assertEqual(pronounce_ordinal(number, "bg"), spoken)
        # ИБЕ p. 1: «Правилната форма на числителното е четиресети»
        self.assertEqual(pronounce_ordinal(40, "bg"), "четиресети")
        # bg.wikipedia «Числително име» (bgwiki_chislitelno_ime.txt): «девети, осемнадесети, сто петдесет и шести»
        self.assertEqual(pronounce_ordinal(156, "bg"), "сто петдесет и шести")

    def test_ordinal_follows_the_gender_of_the_noun(self):
        # ИБЕ p. 1: «петнайсети турнир, петнайсета песен»
        self.assertEqual(pronounce_ordinal(15, "bg"), "петнайсети")
        self.assertEqual(pronounce_ordinal(15, "bg", gender=GrammaticalGender.FEMININE), "петнайсета")

    def test_round_ordinals(self):
        # en.wiktionary (enwikt_bg_dvesta.txt, enwikt_bg_chetiristotin.txt, enwikt_bg_hilyada.txt):
        # «Ordinal: двусто́тен», «Ordinal: четиристо́тен», «Ordinal: хи́ляден»
        for number, spoken in [(200, "двусто́тен"), (400, "четиристо́тен"), (1000, "хи́ляден")]:
            with self.subTest(number=number):
                self.assertEqual(pronounce_ordinal(number, "bg"), _unstressed(spoken))

    def test_one_takes_the_gender_of_the_noun(self):
        # en.wiktionary «един» (enwikt_bg_edin.txt): «(feminine една́, neuter едно́)»
        self.assertEqual(pronounce_number(1, "bg", gender=GrammaticalGender.FEMININE), _unstressed("една́"))
        self.assertEqual(pronounce_number(1, "bg", gender=GrammaticalGender.NEUTRAL), _unstressed("едно́"))

    def test_thousands(self):
        # en.wiktionary «хиляда» (enwikt_bg_hilyada.txt): «Три хиляди овце», «сто хиляди души»
        self.assertEqual(pronounce_number(3000, "bg"), "три хиляди")
        self.assertEqual(pronounce_number(100000, "bg"), "сто хиляди")

    def test_fraction(self):
        # bg.wikipedia «Числително име»: «например 5/8, чете се пет осми»
        self.assertEqual(pronounce_fraction("5/8", "bg"), "пет осми")


if __name__ == "__main__":
    unittest.main()
