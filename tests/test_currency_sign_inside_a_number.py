"""A mention can hold the currency sign between its minus and its number ("-$2 million"). The digits keep the sign."""
import pytest
from numtag import Form, Kind, NumberMention, Part, Role

from ovos_number_parser import numbers_to_digits, numtag_readers


def price(text, minus, value, count, scale=None):
    """The mention of all of ``text``: a minus, a currency sign, the count and perhaps a scale word."""
    at = text.index(count)
    parts = [Part(Role.MINUS, (0, len(minus)), minus), Part(Role.COUNT, (at, at + len(count)), count, count)]
    if scale:
        at = text.index(scale)
        parts.append(Part(Role.SCALE, (at, at + len(scale)), scale, "1000000"))
    return NumberMention((0, len(text)), text, value, Kind.CARDINAL, Form.MIXED if scale else Form.DIGITS, None, parts=tuple(parts))


@pytest.mark.parametrize("text, mention, written", [
    ("-$2 million", price("-$2 million", "-", "-2000000", "2", "million"), "-$2000000"),
    ("minus $2 million", price("minus $2 million", "minus", "-2000000", "2", "million"), "-$2000000"),
    ("minus US$5", price("minus US$5", "minus", "-5", "5"), "-US$5"),
    ("-$5", price("-$5", "-", "-5", "5"), "-$5"),
])
def test_the_currency_sign_stays(monkeypatch, text, mention, written):
    monkeypatch.setattr(numtag_readers, "tag_numbers", lambda *args, **options: [mention])
    assert numbers_to_digits(text, "en") == written


@pytest.mark.parametrize("text, written", [("minus five", "-5"), ("minus two million dollars", "-2000000 dollars"), ("$2 million", "$2000000")])
def test_the_other_numbers_do_not_change(text, written):
    assert numbers_to_digits(text, "en") == written
