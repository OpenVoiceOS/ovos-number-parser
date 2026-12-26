"""Swedish numbers are spoken by numtag."""
import importlib
import unittest

from ovos_number_parser import pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender


class TestSwedishNumtagWriter(unittest.TestCase):

    def test_module_is_gone(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("ovos_number_parser.numbers_sv")

    def test_thousand_has_no_gap_and_no_trailing_space(self):
        # Myndigheternas skrivregler §12.1.2: «tvåtusenfemhundratrettiofem kronor», «omkring tusen
        # deltagare»; Språkrådets snabba skrivregler §5.2: «femhundra, tvåtusen»
        self.assertEqual(pronounce_number(1000, "sv"), "tusen")
        self.assertEqual(pronounce_number(2000, "sv"), "tvåtusen")
        self.assertEqual(pronounce_number(2023, "sv"), "tvåtusentjugotre")
        self.assertEqual(pronounce_number(1000000, "sv"), "en miljon")

    def test_a_bare_hundred_has_no_ett(self):
        # sv.wiktionary «hundra»: «Varianter: etthundra»
        self.assertEqual(pronounce_number(100, "sv"), "hundra")

    def test_decimal_has_no_padding_zeros(self):
        # Isof Frågelådan 21402: «10,85 ... tio komma åttiofem»; Språkrådets snabba skrivregler §5.1.2
        # writes a decimal with the digits it has
        self.assertEqual(pronounce_number(2.5, "sv"), "två komma fem")
        self.assertEqual(pronounce_number(0.5, "sv"), "noll komma fem")

    def test_one_follows_the_gender_of_the_noun(self):
        # ICU RBNF sv: «spellout-cardinal-reale» reads 21 «tjugoen»; the bare count is «ett»
        self.assertEqual(pronounce_number(21, "sv"), "tjugoett")
        self.assertEqual(pronounce_number(21, "sv", gender=GrammaticalGender.FEMININE), "tjugoen")
        self.assertEqual(pronounce_number(21, "sv", gender=GrammaticalGender.NEUTRAL), "tjugoett")
        self.assertEqual(pronounce_ordinal(1, "sv"), "första")

    def test_ordinals_flag_reads_the_ordinal(self):
        # sv.wikipedia «Räkneord» lists the ordinals «tredje» and «tjugoförsta»
        self.assertEqual(pronounce_number(3, "sv", ordinals=True), "tredje")
        self.assertEqual(pronounce_number(21, "sv", ordinals=True), "tjugoförsta")

    def test_ordinal_of_a_fraction_raises(self):
        with self.assertRaises(NotImplementedError):
            pronounce_ordinal(1.5, "sv")

    def test_a_triljard_is_a_word(self):
        # sv.wiktionary «triljard»: «talet 10 21 = 1 000 000 000 000 000 000 000 = ett tusen triljoner»
        self.assertEqual(pronounce_number(10 ** 21, "sv"), "en triljard")

    def test_the_ordinal_of_a_triljard(self):
        # inferred from sv.wiktionary «triljard» and the -te ordinal of «miljard», «miljardte»
        try:
            ordinal = pronounce_ordinal(10 ** 21, "sv")
        except NotImplementedError as err:
            self.fail(f"no ordinal: {err}")
        self.assertEqual(ordinal, "triljardte")


if __name__ == "__main__":
    unittest.main()
