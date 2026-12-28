"""Korean, Latvian, Swahili and Vietnamese speak through numtag."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.util import GrammaticalGender

F = GrammaticalGender.FEMININE


class TestWriters(unittest.TestCase):

    def test_latvian(self):
        """A count that ends in "viens" takes the singular "tūkstotis" (Tēzaurs.lv, "tūkstotis"), 10^12 is
        "triljons" (Tēzaurs.lv, "triljons"), and a decimal reads masculine digits."""
        self.assertEqual(pronounce_number(21000, "lv"), "divdesmit viens tūkstotis")
        self.assertEqual(pronounce_number(10 ** 12, "lv"), "viens triljons")
        self.assertEqual(pronounce_number(2.5, "lv"), "divi komats pieci")
        self.assertEqual(pronounce_number(21, "lv", gender=F), "divdesmit viena")

    def test_swahili(self):
        """The last part after a thousand takes "na" (Wikipedia ya Kiswahili, «Elfu»: "Elfu moja na moja" is 1001)."""
        self.assertEqual(pronounce_number(1001, "sw"), "elfu moja na moja")
        self.assertEqual(pronounce_number(1100, "sw"), "elfu moja na mia moja")
        self.assertEqual(pronounce_ordinal(3, "sw"), "wa tatu")

    def test_korean_and_vietnamese(self):
        self.assertEqual(pronounce_number(12345, "ko"), "만 이천삼백사십오")
        self.assertEqual(pronounce_ordinal(12, "ko"), "열두째")
        self.assertEqual(pronounce_number(2026, "vi"), "hai nghìn không trăm hai mươi sáu")
        self.assertEqual(pronounce_ordinal(4, "vi"), "thứ tư")

    def test_a_fraction_with_no_fraction_words_reads_its_decimal_value(self):
        """3/4 is 0.75. A cardinal and an ordinal ("삼 넷째") are no fraction in these languages."""
        for lang, spoken in (("ko", "영점칠오"), ("lv", "nulle komats septiņi pieci"),
                             ("sw", "sifuri nukta saba tano"), ("vi", "không phẩy bảy năm")):
            with self.subTest(lang=lang):
                self.assertEqual(pronounce_fraction("3/4", lang), spoken)

    def test_a_fraction_keeps_its_whole_part_and_its_first_digit(self):
        """5/2 is 2.5, 1/5000 is 0.0002 and 10^13/8 + 1/8 is 1250000000000.125."""
        for lang, fraction, spoken in (
                ("ko", "5/2", "이점오"), ("lv", "5/2", "divi komats pieci"), ("vi", "5/2", "hai phẩy năm"),
                ("ko", "1/5000", "영점영영영이"), ("lv", "1/5000", "nulle komats nulle nulle nulle divi"),
                ("sw", "1/5000", "sifuri nukta sifuri sifuri sifuri mbili"),
                ("vi", "1/5000", "không phẩy không không không hai"),
                ("ko", "10000000000001/8", "일조 이천오백억점일이오")):
            with self.subTest(lang=lang, fraction=fraction):
                self.assertEqual(pronounce_fraction(fraction, lang), spoken)

    def test_a_fraction_past_the_maximum_does_not_raise(self):
        for lang in ("ko", "sw", "vi"):
            with self.subTest(lang=lang):
                self.assertEqual(pronounce_fraction("10000000000000000001/2", lang), "5,000,000,000,000,000,000")


if __name__ == "__main__":
    unittest.main()
