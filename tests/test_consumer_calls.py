"""The calls that consumers of the package make, with the answers they need.

simple_NER passes ``numbers_to_digits(text, lang)`` to ovos-date-parser
``extract_datetime`` (``simple_NER/annotators/temporal_ner.py``), so a clock
time has to keep its half hour. ovos-ha-pipeline calls ``extract_number`` on
the whole utterance (``NumberKeyword.match``), so a unit word after a count
must leave the count alone.
"""
import unittest

from ovos_number_parser import extract_number, numbers_to_digits


class TestClockTimeKeepsItsHalfHour(unittest.TestCase):
    def test_numbers_to_digits(self):
        # German "halb drei" is half an hour before three: the date parser
        # reads "halb 3" as 2:30; French "et demie" and Galician "e media"
        # after an hour are its half hour
        for text, lang, expected in (
                ("um halb drei", "de-DE", "um halb 3"),
                ("weck mich um halb drei", "de-DE", "weck mich um halb 3"),
                ("à cinq heures et demie", "fr-FR", "à 5 heures et demie"),
                ("dans deux heures et demie", "fr-FR", "dans 2 heures et demie"),
                ("ás cinco e media", "gl-ES", "ás 5 e media"),
                ("dentro de dúas horas e media", "gl-ES",
                 "dentro de 2 horas e media"),
                ("a las cinco i meia", "mwl", "a las 5 i meia"),
                ("rendez-vous à midi et demi", "fr-FR",
                 "rendez-vous à midi et demi")):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(numbers_to_digits(text, lang), expected)


class TestVietnameseHalfOfAUnit(unittest.TestCase):
    def test_the_half_keeps_its_word(self):
        # "rưỡi" is half of the unit or of the hour before it: "hai rưỡi
        # chiều" is 2:30 in the afternoon, "2 tháng rưỡi" is 2.5 months
        for text, expected in (
                ("hai rưỡi chiều", "2 rưỡi chiều"),
                ("ba giờ rưỡi", "3 giờ rưỡi"),
                ("2 tháng rưỡi nữa", "2 tháng rưỡi nữa"),
                ("hai tháng rưỡi nữa", "2 tháng rưỡi nữa"),
                ("hẹn giờ hai tiếng rưỡi", "hẹn giờ 2 tiếng rưỡi")):
            with self.subTest(text=text):
                self.assertEqual(numbers_to_digits(text, "vi-VN"), expected)

    def test_half_of_a_scale_word_is_a_whole_number(self):
        # half of a million is 500000
        self.assertEqual(numbers_to_digits("hai triệu rưỡi", "vi-VN"), "2500000")


class TestOtherFractionsAreValues(unittest.TestCase):
    def test_numbers_to_digits(self):
        for text, lang, expected in (
                ("trois quarts", "fr-FR", "0.75"),
                ("deux et demi", "fr-FR", "2.5"),
                ("tres cuartos", "gl-ES", "0.75")):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(numbers_to_digits(text, lang), expected)


class TestUnitAfterACount(unittest.TestCase):
    def test_seconds(self):
        # "secondi" and "segons" are the unit "seconds" after a count
        for text, lang, expected in (
                ("dieci secondi", "it-IT", 10),
                ("trenta secondi", "it-IT", 30),
                ("tra dieci secondi", "it-IT", 10),
                ("vint segons", "ca-ES", 20),
                ("trenta segons", "ca-ES", 30),
                ("d aquí a vint segons", "ca-ES", 20)):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(extract_number(text, lang), expected)


class TestPronouncedThousands(unittest.TestCase):
    def test_a_thousand_and_its_rest(self):
        # pronounce_number(1001, "en") is "one thousand, one"
        for text, lang, expected in (
                ("one thousand, one", "en-US", 1001),
                ("two thousand, twenty three", "en-US", 2023),
                ("mil e un segundos", "gl-ES", 1001)):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(extract_number(text, lang), expected)


if __name__ == "__main__":
    unittest.main()
