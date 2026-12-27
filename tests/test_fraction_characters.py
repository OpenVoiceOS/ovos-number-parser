"""A fraction character ("½") has the value that numtag reads, and it never raises: str.isnumeric() is True for it,
but int() and float() reject it."""
import pytest
from numtag import tag_numbers

from ovos_number_parser import extract_number, extract_number_spans, numbers_to_digits

LANGS = ("an", "ast", "ca", "da", "de", "en", "es", "eu", "fr", "gl", "it", "mwl", "nb", "nl", "nn", "oc", "pt", "ro", "sv")


@pytest.mark.parametrize("text", ["½", "2½", "2½ kg", "5 ¾ kg", "½e"])
@pytest.mark.parametrize("lang", LANGS)
def test_the_value_is_the_one_of_numtag(lang, text):
    expected = [(*m.char_span, float(m.number)) for m in tag_numbers(text, lang)]
    assert [(s.start, s.end, float(s.value)) for s in extract_number_spans(text, lang)] == expected
    first = extract_number(text, lang)
    assert first is False if not expected else float(first) == expected[0][2]


@pytest.mark.parametrize("lang", LANGS)
def test_the_characters_stay_as_written(lang):
    assert numbers_to_digits("2½ kg", lang) == "2½ kg"
