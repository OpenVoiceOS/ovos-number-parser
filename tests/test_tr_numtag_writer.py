"""Turkish numbers are spoken by numtag."""
import unittest

from ovos_number_parser import pronounce_fraction, pronounce_number, pronounce_ordinal


class TestTurkishNumtagWriter(unittest.TestCase):

    def test_whole_numbers(self):
        self.assertEqual(pronounce_number(21, "tr"), "yirmi bir")
        self.assertEqual(pronounce_number(1234, "tr"), "bin iki yüz otuz dört")
        self.assertEqual(pronounce_number(-5, "tr"), "eksi beş")

    def test_ordinals(self):
        self.assertEqual(pronounce_ordinal(21, "tr"), "yirmi birinci")
        self.assertEqual(pronounce_ordinal(200, "tr"), "iki yüzüncü")
        self.assertEqual(pronounce_ordinal(1000, "tr"), "bininci")

    def test_decimals(self):
        self.assertEqual(pronounce_number(3.14, "tr"), "üç virgül bir dört")

    def test_fractions(self):
        self.assertEqual(pronounce_fraction("1/2", "tr"), "yarım")
        self.assertEqual(pronounce_fraction("1/3", "tr"), "üçte bir")
        self.assertEqual(pronounce_fraction("2/3", "tr"), "üçte iki")
        # TDK: çeyrek = "Dörtte bir"
        self.assertEqual(pronounce_fraction("1/4", "tr"), "dörtte bir")
        self.assertEqual(pronounce_fraction("7/2", "tr"), "üç buçuk")

    def test_scientific_flag(self):
        for number in (2000,):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "tr", scientific=True),
                                 "iki çarpı on üzeri üç")

    def test_past_the_numtag_maximum_reads_scientifically(self):
        self.assertEqual(pronounce_number(10 ** 18, "tr"), "bir çarpı on üzeri on sekiz")


if __name__ == "__main__":
    unittest.main()
