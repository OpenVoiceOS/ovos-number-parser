"""docs/migration.md names each public function, and each "same" statement holds in both packages."""
import re
import subprocess
import sys
from pathlib import Path

import ovos_number_parser
import pytest
from numtag import Kind, OutOfRangeError, numbers_to_digits, spell, tag_numbers
from ovos_number_parser.util import DigitPronunciation, GrammaticalGender

DOCS = Path(__file__).resolve().parent.parent / "docs"
PAGE = (DOCS / "migration.md").read_text(encoding="utf-8")


def test_the_page_names_each_public_function():
    api = set(re.findall(r"`(\w+)(?:\([^`]*\))?`", (DOCS / "api.md").read_text(encoding="utf-8")))
    public = {name for name, value in vars(ovos_number_parser).items() if not name.startswith("_") and callable(value)
              and (value.__module__ == "ovos_number_parser"
                   or name in api and value.__module__.startswith("ovos_number_parser"))}
    assert {"extract_number", "nice_number_nl", "pronounce_ordinal_kab", "GrammaticalGender"} <= public
    assert sorted(public - set(re.findall(r"\w+", PAGE))) == []


def words(number, lang, **options):
    return spell(number, lang, first=True, **options)[0].text


def first_number(text, lang):
    return next((m.number for m in tag_numbers(text, lang) if m.kind is not Kind.ORDINAL), None)


CARDINALS = [0, 1, 2, 7, 16, 21, 45, 80, 99, 100, 101, 500, 1100, 1999, 2023, 21000, 1000000, 1234567, -5]
DECIMALS = [0.5, 1.5, 2.25, 3.14, 10.01, 0.001, 3.14159, 100.5, -1.5, 7.3]
ORDINALS = [*range(1, 13), 20, 21, 30, 50, 99, 100, 101]
FRACTIONS = ["1/2", "1/3", "2/3", "1/4", "3/4", "1/5", "2/5", "5/8", "7/10", "1/8"]


@pytest.mark.parametrize("lang", ["en", "de", "fr", "es", "it", "pt", "pl", "da"])
def test_the_calls_of_the_table_give_the_same_words(lang):
    for number in CARDINALS + DECIMALS:
        assert words(number, lang) == ovos_number_parser.pronounce_number(number, lang)
        assert words(number, lang, gender="feminine") == ovos_number_parser.pronounce_number(
            number, lang, gender=GrammaticalGender.FEMININE)
    for number in ORDINALS:
        assert words(number, lang, form="ordinal") == ovos_number_parser.pronounce_ordinal(number, lang)
        assert words(number, lang, form="ordinal") == ovos_number_parser.pronounce_number(number, lang, ordinals=True)
    for fraction in FRACTIONS:
        assert words(fraction, lang) == ovos_number_parser.pronounce_fraction(fraction, lang)


@pytest.mark.parametrize("lang,gender", [("he", "feminine"), ("el", "neuter")])
def test_the_gender_of_ordinals_true(lang, gender):
    for number in range(1, 102):
        old = ovos_number_parser.pronounce_number(number, lang, ordinals=True)
        assert old == words(number, lang, form="ordinal", gender=gender)


@pytest.mark.parametrize("lang", ["es", "de", "cs", "it", "sv", "bg", "el", "he"])
def test_the_masculine_of_this_package(lang):
    gender = {"gender": "masculine"} if lang in ("el", "he") else {}
    for number in CARDINALS:
        old = ovos_number_parser.pronounce_number(number, lang, gender=GrammaticalGender.MASCULINE)
        assert old == words(number, lang, **gender)
    assert gender or words(1, lang, gender="masculine") != words(1, lang)


@pytest.mark.parametrize("code", ["ar", "kab", "nl"])
def test_the_functions_of_one_language(code):
    for number in (1, 2, 11, 12, 20, 21, 22, 31, 42, 100):
        assert getattr(ovos_number_parser, f"pronounce_number_{code}")(number) == words(number, code)
        assert getattr(ovos_number_parser, f"pronounce_ordinal_{code}")(number) == words(number, code, form="ordinal")


def test_the_differences_that_the_page_names():
    speak = ovos_number_parser.pronounce_number
    assert speak(2023, "en-US") == speak(2023, "en") == words(2023, "en") != words(2023, "en-US")
    for lang in ("de-CH", "de-LI"):
        assert (speak(30, lang), words(30, lang)) == ("dreißig", "dreissig")
    assert (speak(100, "mk"), words(100, "mk")) == ("еднасто", "сто")
    assert (speak(3.14, "sr"), words(3.14, "sr")) == ("три кома једно четири", "три кома један четири")
    assert (speak(10 ** 6, "zh-TW"), words(10 ** 6, "zh-TW")) == ("一百萬", "一百万")
    assert speak(2.25, "en", digits=DigitPronunciation.FULL_NUMBER) == "two point two five"
    assert words(2.25, "en", decimals="number") == "two point twenty-five"
    assert ovos_number_parser.nice_number_nl(5.5) == "5 en één half"
    assert words(999, "cy")
    with pytest.raises(OutOfRangeError):
        words(1000, "cy")
    for lang in ("bg", "bs", "hr", "sk"):
        assert words(2.25, lang) == words(2.25, lang, decimals="number") != words(2.25, lang, decimals="digits")
    for lang in ("an", "ro"):
        assert words(2.25, lang) == words(2.25, lang, decimals="digits") != words(2.25, lang, decimals="number")
    for lang in ("ko", "lt", "lv", "sw", "vi"):
        assert ovos_number_parser.pronounce_fraction("3/4", lang) == words(0.75, lang)


def test_the_arabic_decimal_sign():
    text = "٣٫١٤"
    assert ovos_number_parser.extract_number(text, "ar") == first_number(text, "ar") == 3.14
    assert ovos_number_parser.extract_number(text, "en") == 3
    assert [m.number for m in tag_numbers(text, "en", native_digits=True)] == [3.14]


def test_the_test_of_a_whole_text_keeps_its_spaces():
    assert ovos_number_parser.is_fractional(" half ", "en") == 0.5
    assert ovos_number_parser.is_fractional("hello", "en") is ovos_number_parser.is_ordinal("hello", "en") is False
    assert tag_numbers(" half ", "en")[0].char_span == (1, 5)


TEXTS = {
    "en": ["set a timer for five minutes", "I have two cats and 3 dogs", "twenty one", "one hundred and five euros",
           "three point five", "two thousand and twenty four", "the third of five", "half an hour", "minus ten degrees",
           "turn on the light", "1,500 people", "seventy-two"],
    "de": ["stelle einen timer auf fünf minuten", "ich habe zwei katzen und 3 hunde", "einundzwanzig",
           "hundertfünf euro", "drei komma fünf", "zweitausendvierundzwanzig", "minus zehn grad", "mach das licht an",
           "zweiundsiebzig", "sechzehn uhr", "elf"],
    "fr": ["mets un minuteur de cinq minutes", "j'ai deux chats et 3 chiens", "vingt et un", "cent cinq euros",
           "trois virgule cinq", "deux mille vingt-quatre", "moins dix degrés", "allume la lumière",
           "soixante-douze", "seize heures", "onze"],
    "pt": ["põe um temporizador de cinco minutos", "tenho dois gatos e 3 cães", "vinte e um", "cento e cinco euros",
           "três vírgula cinco", "dois mil e vinte e quatro", "menos dez graus", "acende a luz", "setenta e dois",
           "dezasseis horas", "onze"],
}


@pytest.mark.parametrize("lang,text", [(lang, text) for lang, texts in TEXTS.items() for text in texts])
def test_a_text_reads_the_same(lang, text):
    assert ovos_number_parser.extract_number(text, lang) == (False if (new := first_number(text, lang)) is None else new)
    assert ovos_number_parser.numbers_to_digits(text, lang) == numbers_to_digits(text, lang)


def test_the_import_warns_with_the_address_of_the_page():
    probe = subprocess.run([sys.executable, "-W", "always::DeprecationWarning", "-c", "import ovos_number_parser"],
                           capture_output=True, text=True, check=True)
    lines = [line for line in probe.stderr.splitlines() if "ovos-number-parser is deprecated" in line]
    assert len(lines) == 1
    assert lines[0].startswith("<string>:1: DeprecationWarning")
    assert lines[0].endswith("ovos-number-parser/blob/dev/docs/migration.md")
