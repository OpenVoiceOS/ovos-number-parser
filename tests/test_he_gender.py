import pytest

from ovos_number_parser import GrammaticalGender, pronounce_number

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


@pytest.mark.parametrize("number,expected", FEMININE)
def test_feminine(number, expected):
    assert pronounce_number(number, "he", gender=GrammaticalGender.FEMININE) == expected


@pytest.mark.parametrize("number,expected", FEMININE)
def test_default_is_feminine(number, expected):
    assert pronounce_number(number, "he") == expected


def test_large_number_reads_in_the_feminine():
    assert pronounce_number(10 ** 25, "he") == "אחת כפול עשר בחזקת עשרים וחמש"
