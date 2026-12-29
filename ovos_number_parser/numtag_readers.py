"""Read numbers in text through numtag, for the languages in ``NUMTAG_LANGS``.

numtag finds every number in a text with its exact value as a digit string
("1002", "-2.5", "1/3") and its character span. The readers here convert
each value once, at this boundary, to the ``int`` or ``float`` that the
public API returns. A value that ``str`` cannot write as an ``int`` is no
number, as ``extract_number`` rules for the other languages.
"""
import math
import re
import sys
import unicodedata
from fractions import Fraction
from functools import lru_cache
from typing import List, Optional, Tuple, Union

from linguatag import closest_lang, is_arabic_variety, standardize_lang
from numtag import Form, Kind, NumberMention, Role, tag_numbers
from numtag import Scale as NumtagScale

from ovos_number_parser.util import Scale

#: languages whose readers are numtag: every language numtag reads. The
#: numbers_xx.py modules hold the writers only, and a language with no such
#: module has no writer here
NUMTAG_LANGS = frozenset({
    "an", "ar", "ast", "az", "bg", "bn", "ca", "cs", "da",
    "de", "el", "en", "eo", "es", "et", "eu", "fa", "fi",
    "fr", "fy", "gl", "he", "hi", "hr", "hu", "id", "it",
    "ja", "kab", "ko", "lb", "lt", "lv", "ms", "mt", "mwl", "mwr", "nb", "ne",
    "nl", "nn", "oc", "pl", "pt", "ro", "ru", "sk", "sl",
    "sq", "sr", "sv", "sw", "tr", "uk", "vi", "zh"})

#: languages whose numbers_to_digits writes the cardinal words of a fraction
#: in digits and keeps the fraction words ("dois e meio" is "2 e meio"); the
#: other languages write the value as a decimal ("one third" is
#: "0.3333333333333333")
_FRACTION_WORDS_KEPT = frozenset({"pt"})

#: the word for half an hour or, in Vietnamese, half of any unit. A fraction
#: that ends in it keeps its words, for the date reader ("cinq heures et demie"
#: is "5 heures et demie", "hai rưỡi chiều" is "2 rưỡi chiều")
_HALF_HOUR_WORD = {"fr": "demie", "gl": "media", "mwl": "meia", "vi": "rưỡi"}

#: one-letter Hebrew prefixes glued to a number word: ב "in", ל "to", מ
#: "from", כ "about", ה "the", ש "that". numtag keeps the letter in the span
#: of the number
_HE_PREFIXES = frozenset("בלמכהש")


def routed(lang: str) -> bool:
    """Whether numtag reads the numbers of ``lang``."""
    return isinstance(lang, str) and _base(lang) is not None


@lru_cache(maxsize=4096)
def _base(lang: str) -> Optional[str]:
    """The numtag language that ``lang`` names, or None."""
    lang = lang.strip()
    if is_arabic_variety(lang):
        return "ar"
    return closest_lang(standardize_lang(lang).partition("-")[0], sorted(NUMTAG_LANGS))


def _numtag_lang(lang: str) -> str:
    """The tag numtag reads: "pt-BR" stays, "no" is "nb"."""
    base = _base(lang)
    if base == "ar":
        return base
    tag = standardize_lang(lang.strip())
    return tag if tag.partition("-")[0] in NUMTAG_LANGS else base


def _scale(scale: Optional[Scale], short_scale: Optional[bool]) -> Optional[NumtagScale]:
    """The scale the caller asked for; None leaves the language's own."""
    if scale is not None:
        return NumtagScale(Scale(scale).value)
    if short_scale is not None:
        return NumtagScale.SHORT if short_scale else NumtagScale.LONG
    return None


#: digits of other scripts, read as the digits they write ("١" is 1)
_WESTERN_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "0123456789" * 2)
#: numbers_to_digits also writes Devanagari and Bengali digits in Western
#: digits and the Arabic decimal separator as a point ("١٢٫٥" is "12.5")
_WRITTEN_DIGITS = _WESTERN_DIGITS | str.maketrans("०१२३४५६७८९০১২৩৪৫৬৭৮৯٫", "0123456789" * 2 + ".")
#: a German clock time written with a point, as speech to text writes it
#: ("13.30 Uhr"); numbers_to_digits writes it with a colon
_DE_CLOCK = re.compile(r"\b([01]?[0-9]|2[0-4])\.([0-5][0-9]?)(?=\s+(?:uhr|pm|a\.m\.|p\.m\.)(?!\w))",
                       re.IGNORECASE)
#: an underscore between two letters, which spells a space ("twenty_one")
_UNDERSCORE = re.compile(r"(?<=[^\W\d_])_(?=[^\W\d_])")


def _prepare(text: str) -> str:
    """``text`` with each character numtag does not read replaced by one it
    reads, so every offset stays the same."""
    return _UNDERSCORE.sub(" ", text.translate(_WESTERN_DIGITS))


def number(value: str, kind: Kind = Kind.DECIMAL) -> Optional[Union[int, float]]:
    """The ``int`` or ``float`` of a numtag value of ``kind``, or None when the value is
    an integer with more digits than ``str`` can write.
    When a ``float`` cannot hold the fraction or the value, a decimal rounds half up to
    an ``int``, and a mixed number ("9007199254740993 1/2") gives its whole part with every digit."""
    whole = value.lstrip("-").split(".")[0].split("/")[0]
    if len(whole) > sys.get_int_max_str_digits() > 0:
        return None
    if "/" not in value and "." not in value:
        return int(value)
    try:
        exact = Fraction(value)
        approx = float(exact)
    except ValueError:
        return None
    except OverflowError:
        approx = math.inf
    if exact.denominator == 1 or (kind is Kind.FRACTION and approx.is_integer() and abs(exact) >= 1):
        return int(exact)
    if approx.is_integer() or math.isinf(approx):
        rounded = (2 * abs(exact.numerator) + exact.denominator) // (2 * exact.denominator)
        return -rounded if exact < 0 else rounded
    return approx


def _tag(text: str, lang: str, scale: Optional[NumtagScale]) -> List[NumberMention]:
    """The numbers of ``text``. Luxembourg also writes German: an lb text reads as German
    when German finds more of it and holds each number that Luxembourgish finds, because
    "sechs", "null" and digits are words of both ("zwei Komma sechs" is 2.6)."""
    text = _prepare(text)
    found = tag_numbers(text, _numtag_lang(lang), scale=scale)
    if _base(lang) != "lb":
        return found
    german = tag_numbers(text, "de", scale=scale)
    spans, german_spans = [m.char_span for m in found], [m.char_span for m in german]
    inside = all(any(a <= start and end <= b for a, b in german_spans) for start, end in spans)
    larger = (len(german) > len(found)
              or sum(b - a for a, b in german_spans) > sum(b - a for a, b in spans))
    return german if inside and larger else found


def mentions(text: str, lang: str, short_scale: Optional[bool] = None, ordinals: bool = False,
             scale: Optional[Scale] = None) -> List[Tuple[NumberMention, Union[int, float]]]:
    """Each number in ``text`` that the API reads, with its value: no ordinal
    unless asked for, and no value that ``str`` cannot write."""
    if not isinstance(text, str):
        return []
    found = []
    for mention in _tag(text, lang, _scale(scale, short_scale)):
        if ordinals or mention.kind is not Kind.ORDINAL:
            value = number(mention.value, mention.kind)
            if value is not None:
                found.append((mention, value))
    return found


def extract_number(text: str, lang: str, short_scale: Optional[bool] = None,
                   ordinals: bool = False,
                   scale: Optional[Scale] = None) -> Union[int, float, bool]:
    """The value of the first number in ``text``, or False."""
    found = mentions(text, lang, short_scale, ordinals, scale)
    return found[0][1] if found else False


def _one(text: str, lang: str, scale: Optional[Scale], kind: Kind,
         short_scale: Optional[bool] = None) -> Optional[NumberMention]:
    """The number ``text`` is, when all of it is one number of ``kind``."""
    found = _tag(text, lang, _scale(scale, short_scale))
    if len(found) == 1 and found[0].char_span == (0, len(text)) and found[0].kind is kind:
        return found[0]
    return None


def _answer(mention: Optional[NumberMention]) -> Union[int, float, bool]:
    """The value of ``mention``, or False."""
    value = number(mention.value, mention.kind) if mention else None
    return False if value is None else value


def is_fractional(text: str, lang: str, short_scale: Optional[bool] = None,
                  scale: Optional[Scale] = None) -> Union[float, bool]:
    """The value of ``text`` when all of it is one fraction, or False."""
    if not isinstance(text, str):
        return False
    return _answer(_one(text.strip(), lang, scale, Kind.FRACTION, short_scale))


def is_ordinal(text: str, lang: str) -> Union[int, bool]:
    """The value of ``text`` when all of it is one ordinal, or False."""
    if not isinstance(text, str):
        return False
    return _answer(_one(text.strip(), lang, None, Kind.ORDINAL))


def _fraction_words(text: str, lang: str, scale: Optional[Scale]) -> str:
    """The words of a fraction with each count in digits and each fraction
    word kept: "dois e meio" is "2 e meio", "dois milhões e um quarto" is
    "2000000 e 1 quarto", "doze vinte e cinco avos" is "12 25 avos"."""
    head, joiner, tail = text.rpartition(" e ")
    if joiner and _one(tail, lang, scale, Kind.FRACTION):
        return numbers_to_digits(head, lang, scale) + joiner + _fraction_words(tail, lang, scale)
    words, out, at = text.split(" "), [], 0
    while at < len(words):
        for end in range(len(words), at, -1):
            count = _one(" ".join(words[at:end]), lang, scale, Kind.CARDINAL)
            if count:
                out.append(count.value)
                at = end
                break
        else:
            out.append(words[at])
            at += 1
    return " ".join(out)


def _keeps_words(mention: NumberMention, words: str, base: str) -> bool:
    """Whether numbers_to_digits keeps the fraction words of ``words``."""
    if mention.kind is not Kind.FRACTION or Fraction(mention.value).denominator == 1:
        return False
    words = words.lower()
    if base in _FRACTION_WORDS_KEPT:
        return True
    # French "midi et demi" has the masculine word, with no count before it
    return words.split()[-1] == _HALF_HOUR_WORD.get(base) or (base == "fr" and words == "demi")


def _prefix(mention: NumberMention, words: str, lang: str, scale: Optional[Scale]) -> str:
    """The Hebrew prefix letter glued to ``words``, when the words after it
    are the same number; else no letter."""
    if _base(lang) != "he" or words[0] not in _HE_PREFIXES:
        return ""
    rest = _one(words[1:], lang, scale, mention.kind)
    return words[0] if rest and rest.value == mention.value else ""


def _with_currency(digits: str, mention: NumberMention, utterance: str) -> str:
    """``digits``, the value of ``mention``, with the currency sign that stands
    between its minus and its number: "-$2 million" is "-$2000000"."""
    if mention.parts and mention.parts[0].role is Role.MINUS:
        between = utterance[mention.parts[0].char_span[1]:mention.parts[1].char_span[0]].strip()
        if any(unicodedata.category(char) == "Sc" for char in between):
            return f"-{between}{digits.lstrip('-')}"
    return digits


def numbers_to_digits(utterance: str, lang: str, scale: Optional[Scale] = None,
                      ordinals: bool = False) -> str:
    """``utterance`` with each number written in words put in digits.
    Digits stay as written ("Version 2.0", "007"), in Western digits ("٠٠٧" -> "007");
    a sign word gives the signed value ("minus 5" -> "-5"); ordinals stay unless
    ``ordinals`` is true; "um 13.30 Uhr" in de and lb becomes "um 13:30 Uhr"."""
    out, at = [], 0
    found = mentions(utterance, lang, ordinals=True, scale=scale)
    base = _base(lang)
    for mention, value in found:
        start, end = mention.char_span
        words = utterance[start:end]
        if mention.form is Form.DIGITS and not any(char.isalpha() for char in words):
            written = words.translate(_WRITTEN_DIGITS)
        elif mention.kind is Kind.ORDINAL and not ordinals:
            continue
        else:
            prefix = _prefix(mention, words, lang, scale)
            words = words[len(prefix):]
            if _keeps_words(mention, words, base):
                written = _fraction_words(words, lang, scale)
            else:
                written = _with_currency(str(value) if "/" in mention.value else mention.value, mention, utterance)
            # the readers cannot read "ב3", and Hebrew writes "ב-3"
            written = f"{prefix}-{written}" if prefix else written
        out += [utterance[at:start], written]
        at = end
    out.append(utterance[at:])
    text = "".join(out)
    if base in ("de", "lb"):
        text = _DE_CLOCK.sub(lambda m: f"{m[1]}:{m[2].ljust(2, '0')}", text)
    return text
