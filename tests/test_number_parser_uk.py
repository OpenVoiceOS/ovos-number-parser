import unittest

from ovos_number_parser import extract_number, pronounce_number


class TestUkrainianPronounce(unittest.TestCase):
    """Anchors for spoken Ukrainian numbers."""

    def test_pronounce_number(self):
        expected = {0: 'нуль', 1: 'один', 2: 'два', 3: 'три', 4: 'чотири', 5: "пʼять", 6: 'шість', 7: 'сім', 8: 'вісім', 9: "девʼять", 10: 'десять', 11: 'одинадцять', 12: 'дванадцять', 13: 'тринадцять', 14: 'чотирнадцять', 15: "пʼятнадцять", 16: 'шістнадцять', 17: 'сімнадцять', 18: 'вісімнадцять', 19: "девʼятнадцять", 20: 'двадцять', 21: 'двадцять один', 30: 'тридцять', 42: 'сорок два', 50: "пʼятдесят", 66: 'шістдесят шість', 70: 'сімдесят', 80: 'вісімдесят', 90: "девʼяносто", 99: "девʼяносто девʼять", 100: 'сто', 101: 'сто один', 123: 'сто двадцять три', 200: 'двісті', 500: "пʼятсот", 999: "девʼятсот девʼяносто девʼять", 1000: 'одна тисяча', 2000: 'дві тисячі', 2023: 'дві тисячі двадцять три', 1000000: 'один мільйон', 2000000: 'два мільйони'}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, lang="uk"), spoken)

    def test_pronounce_negative_and_decimal(self):
        expected = {-7: 'мінус сім', -42: 'мінус сорок два', 2.5: "два кома пʼять", 3.14: 'три кома один чотири', -3.5: "мінус три кома пʼять", 0.5: "нуль кома пʼять"}
        for number, spoken in expected.items():
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, lang="uk"), spoken)


class TestUkrainianExtract(unittest.TestCase):
    """Anchors for extracting numbers from Ukrainian text."""

    def test_extract_number(self):
        expected = {0: 'нуль', 1: 'один', 2: 'два', 3: 'три', 4: 'чотири', 5: "п'ять", 6: 'шість', 7: 'сім', 8: 'вісім', 9: "дев'ять", 10: 'десять', 11: 'одинадцять', 12: 'дванадцять', 13: 'тринадцять', 14: 'чотирнадцять', 15: "п'ятнадцять", 16: 'шістнадцять', 17: 'сімнадцять', 18: 'вісімнадцять', 19: "дев'ятнадцять", 20: 'двадцять', 21: 'двадцять один', 30: 'тридцять', 42: 'сорок два', 50: "п'ятдесят", 66: 'шістдесят шість', 70: 'сімдесят', 80: 'вісімдесят', 90: "дев'яносто", 99: "дев'яносто дев'ять", 100: 'сто', 101: 'сто один', 123: 'сто двадцять три', 200: 'двісті', 500: "п'ятсот", 999: "дев'ятсот дев'яносто дев'ять", 1000: 'тисяча', 2000: 'дві тисячі', 2023: 'дві тисячі двадцять три', 1000000: 'мільйон', 2000000: 'два мільйона'}
        for number, spoken in expected.items():
            with self.subTest(spoken=spoken):
                self.assertEqual(extract_number(spoken, lang="uk"), number)

    def test_extract_negative_and_decimal(self):
        expected = {-7: 'мінус сім', -42: 'мінус сорок два', 2.5: "два крапка п'ять", 3.14: 'три крапка один чотири', -3.5: "мінус три крапка п'ять", 0.5: "нуль крапка п'ять"}
        for number, spoken in expected.items():
            with self.subTest(spoken=spoken):
                self.assertEqual(extract_number(spoken, lang="uk"), number)

    def test_extract_from_sentence(self):
        self.assertEqual(extract_number('у мене двадцять один котів', lang="uk"),
                         21)

    def test_no_number(self):
        self.assertIn(extract_number("привіт як справи", lang="uk"), (False, None))


class TestUkrainianRoundTrip(unittest.TestCase):
    """pronounce_number output must be understood by extract_number."""

    def test_round_trip(self):
        for number in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 201, 222, 300, 345, 400, 456, 500, 678, 700, 891, 900, 1000, 1001, 1234, 2000, 2023, 5000, 9999, 10000, 100000, 1000000, 2000000]:
            with self.subTest(number=number):
                spoken = pronounce_number(number, lang="uk")
                self.assertEqual(extract_number(spoken, lang="uk"), number)

    def test_round_trip_negative_and_decimal(self):
        for number in [-7, -42, 2.5, 3.14, -3.5, 0.5]:
            with self.subTest(number=number):
                spoken = pronounce_number(number, lang="uk")
                self.assertEqual(extract_number(spoken, lang="uk"), number)


class TestUkrainianThousands(unittest.TestCase):
    """Hundreds following a thousands group must be added, not dropped."""

    def test_thousand_plus_hundred(self):
        cases = {
            "тисяча сто": 1100,
            "тисяча двісті": 1200,
            "тисяча сто двадцять три": 1123,
            "тисяча одинадцять": 1011,
            "дві тисячі сто": 2100,
            "дві тисячі сто одинадцять": 2111,
            "дві тисячі триста сорок п'ять": 2345,
            "п'ять тисяч дев'ятсот дев'яносто дев'ять": 5999,
        }
        for spoken, number in cases.items():
            with self.subTest(spoken=spoken):
                self.assertEqual(extract_number(spoken, lang="uk"), number)

    def test_hundreds_multiplier_still_works(self):
        # "сотня"/"сотні" as an explicit multiplied hundred is unaffected
        self.assertEqual(extract_number("три сотні", lang="uk"), 300)
        self.assertEqual(extract_number("дві сотні", lang="uk"), 200)
        self.assertEqual(extract_number("сотня", lang="uk"), 100)


class TestUkrainianRoundTripWide(unittest.TestCase):
    """A dense round-trip sweep across four orders of magnitude."""

    def test_round_trip_dense(self):
        numbers = (list(range(0, 2100)) +
                   list(range(2100, 10000, 7)) +
                   list(range(10000, 100000, 137)))
        for number in numbers:
            with self.subTest(number=number):
                spoken = pronounce_number(number, lang="uk")
                self.assertEqual(extract_number(spoken, lang="uk"), number)


class TestUkrainianSentences(unittest.TestCase):
    """Numbers embedded in natural, case-inflected sentences."""

    def test_sentences(self):
        cases = {
            "через дві години": 2,
            "купи дві тисячі яблук": 2000,
            "у мене двадцять один котів": 21,
            "мені тисяча сто років": 1100,
            "нагадай о восьмій": 8,
        }
        for text, number in cases.items():
            with self.subTest(text=text):
                self.assertEqual(extract_number(text, lang="uk"), number)


class TestUkrainianAdversarial(unittest.TestCase):
    """Malformed and number-free input must not raise."""

    def test_empty_and_blank(self):
        for text in ["", "   ", "\n"]:
            with self.subTest(text=text):
                self.assertIn(extract_number(text, lang="uk"), (False, None))

    def test_no_number_words(self):
        for text in ["привіт як справи", "котів багато", "просто текст"]:
            with self.subTest(text=text):
                self.assertIn(extract_number(text, lang="uk"), (False, None))


if __name__ == "__main__":
    unittest.main()
