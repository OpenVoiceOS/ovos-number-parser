import pytest

from ovos_number_parser import GrammaticalGender, pronounce_number
from ovos_number_parser.numbers_he import pronounce_number_he

MASCULINE = [
    (2025, "אלפיים עשרים וחמישה"),
    (1999, "אלף תשע מאות תשעים ותשעה"),
    (1, "אחד"),
    (21, "עשרים ואחד"),
    (14, "ארבעה עשר"),
    (3, "שלושה"),
]
FEMININE = [
    (2025, "אלפיים עשרים וחמש"),
    (1, "אחת"),
    (14, "ארבע עשרה"),
    (3, "שלוש"),
]


@pytest.mark.parametrize("number,expected", MASCULINE)
def test_masculine(number, expected):
    got = pronounce_number(number, "he", gender=GrammaticalGender.MASCULINE)
    assert got == expected
    assert got == pronounce_number_he(number, feminine=False)


@pytest.mark.parametrize("number,expected", FEMININE)
def test_feminine(number, expected):
    assert pronounce_number(number, "he", gender=GrammaticalGender.FEMININE) == expected


@pytest.mark.parametrize("number,expected", FEMININE)
def test_default_is_feminine(number, expected):
    assert pronounce_number(number, "he") == expected


def test_large_number_fallback_keeps_the_gender():
    assert pronounce_number(10 ** 25, "he", gender=GrammaticalGender.MASCULINE) \
        == "אחד כפול עשר בחזקת עשרים וחמישה"
    assert pronounce_number(10 ** 25, "he") == "אחת כפול עשר בחזקת עשרים וחמש"
