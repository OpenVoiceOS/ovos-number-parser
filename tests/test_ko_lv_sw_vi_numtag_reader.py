"""Korean, Latvian, Swahili and Vietnamese read through numtag."""
import unittest

from ovos_number_parser import extract_number_spans, is_fractional, is_ordinal, numbers_to_digits

#: a sentence and its values, each worked out by hand
SENTENCES = {
    "ko": [("십 분 타이머 맞춰 줘", [10]), ("이십오 더하기 삼십", [25, 30]), ("만 이십 세 이상", [20]), ("만 원 주세요", [10000])],
    "lv": [("Uzliec taimeri uz piecām minūtēm", [5]), ("Pamodini mani pēc divdesmit minūtēm", [20]),
           ("Pagaidi divas ar pusi stundas", [2.5])],
    "sw": [("Weka kengele ya dakika kumi", [10]), ("Nina watoto wawili", [2]), ("Nipe robo tatu ya mkate", [0.75]),
           ("Chukua mara moja kwa siku", [1])],
    "vi": [("Hẹn giờ mười phút", [10]), ("Đánh thức tôi sau hai mươi phút", [20]), ("Ba nói đúng rồi", []), ("Tháng ba đi làm lại", [3]),
           ("Đặt bàn cho ba người", [3])],
}


class TestReaders(unittest.TestCase):

    def test_the_values_of_a_sentence(self):
        for lang, rows in SENTENCES.items():
            for text, values in rows:
                with self.subTest(lang=lang, text=text):
                    self.assertEqual([span.value for span in extract_number_spans(text, lang)], values)

    def test_digits(self):
        self.assertEqual(numbers_to_digits("Pamodini mani pēc divdesmit minūtēm", "lv"), "Pamodini mani pēc 20 minūtēm")
        self.assertEqual(numbers_to_digits("Hẹn giờ mười phút", "vi"), "Hẹn giờ 10 phút")

    def test_ordinals_and_fractions(self):
        self.assertEqual(is_ordinal("ya tatu", "sw"), 3)
        self.assertFalse(is_ordinal("nyumba ya milioni hamsini", "sw"))
        self.assertEqual(is_ordinal("thứ tư", "vi"), 4)
        self.assertEqual(is_fractional("robo tatu", "sw"), 0.75)


if __name__ == "__main__":
    unittest.main()
