"""Danish numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestDanishNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_da")

    def test_decimal_has_no_padding_zeros(self):
        # Lex, «decimal»: «På dansk er det kutyme at udtale decimaler separat. Således udtales fx 0,88
        # ikke "nul komma otteogfirs", men "nul komma otte otte"»; a native reader (andlo,
        # text2spoken#709) reads 1,5 as «en komma fem»
        self.assertEqual(pronounce_number(0.5, "da"), "nul komma fem")
        self.assertEqual(pronounce_number(0.88, "da"), "nul komma otte otte")
        self.assertEqual(pronounce_number(1.5, "da"), "en komma fem")

    def test_one_follows_the_gender_of_the_noun(self):
        # Dansk Sprognævn, svarbase SV00017853: «101 gram udtales et hundrede og et gram, og 101 meter
        # udtales et hundrede og en meter»; andlo: «hundrede og en bil», «tusind og et hus»
        self.assertEqual(pronounce_number(101, "da"), "hundrede og en")
        self.assertEqual(pronounce_number(101, "da", gender=GrammaticalGender.FEMININE), "hundrede og en")
        self.assertEqual(pronounce_number(101, "da", gender=GrammaticalGender.NEUTRAL), "hundrede og et")
        self.assertEqual(pronounce_number(1001, "da", gender=GrammaticalGender.NEUTRAL), "tusind og et")

    def test_the_neuter_ordinal_of_two(self):
        # Retskrivningsordbogen, «anden [talord] [neuter] andet»
        self.assertEqual(pronounce_ordinal(2, "da"), "anden")
        self.assertEqual(pronounce_ordinal(2, "da", gender=GrammaticalGender.NEUTRAL), "andet")

    def test_ordinals_flag_reads_the_ordinal(self):
        # Retskrivningsordbogen has «halvtredsende [talord]» and «enogtyvende [talord]»
        self.assertEqual(pronounce_number(3, "da", ordinals=True), "tredje")
        self.assertEqual(pronounce_number(21, "da", ordinals=True), "enogtyvende")
        self.assertEqual(pronounce_number(50, "da", ordinals=True), "halvtredsende")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "da")

    def test_the_count_before_tusind_is_tusind(self):
        # Retskrivningsordbogen, «tusinde [talord] ... Alternativ form: tusind [talord] over tusind,
        # tusind gange»; Nyt fra Sprognævnet 1999/1: «to tusind og to»
        self.assertEqual(pronounce_number(2000, "da"), "to tusind")
        self.assertEqual(pronounce_number(2002, "da"), "to tusind og to")
        self.assertEqual(pronounce_number(2064, "da"), "to tusind og fireogtres")

    def test_og_before_a_final_one_after_a_million(self):
        # Dansk Sprognævn, svarbase SV00017853: «Man vil altså udtale tallene: et hundrede og en, et
        # tusinde og en, en million og en.»
        self.assertEqual(pronounce_number(1000001, "da"), "en million og en")

    def test_a_trilliard_is_a_word(self):
        # Den Danske Ordbog, «trilliard»: «(an)tallet 10 21 (et ettal efterfulgt af 21 nuller)»
        self.assertEqual(pronounce_number(10 ** 21, "da"), "en trilliard")

    def test_the_ordinal_of_a_trilliard(self):
        # inferred from Den Danske Ordbog «trilliard» and the -te ordinal of «milliard», «milliardte»
        try:
            ordinal = pronounce_ordinal(10 ** 21, "da")
        except NotImplementedError as err:
            self.fail(f"no ordinal: {err}")
        self.assertEqual(ordinal, "trilliardte")


if __name__ == "__main__":
    unittest.main()
