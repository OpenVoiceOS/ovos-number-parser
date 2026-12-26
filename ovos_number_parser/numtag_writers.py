"""Speak numbers through numtag, for the languages whose writer is a numtag lexicon.

``spell_number`` is the one adapter: a language module calls it first and
keeps its own code only for the value that numtag refuses.
"""
from decimal import Decimal
from typing import Optional, Union

from numtag import SpokenForm, spell

from ovos_number_parser.util import DigitPronunciation, GrammaticalGender, Scale

#: onp spells the third gender "neutral"; a numtag lexicon spells it "neuter"
_GENDERS = {GrammaticalGender.MASCULINE: "masculine", GrammaticalGender.FEMININE: "feminine",
            GrammaticalGender.NEUTRAL: "neuter"}
#: where onp's masculine is the bare word and numtag's masculine is the form before a
#: noun: it «ventuno» / «ventun», sv «ett» / «en», es «veintiuno» / «veintiún» (onp's neutral), de «eins» / «ein»
_LANG_GENDERS = {
    "cs": {**_GENDERS, GrammaticalGender.MASCULINE: None},
    "de": {**_GENDERS, GrammaticalGender.MASCULINE: None},
    "it": {**_GENDERS, GrammaticalGender.MASCULINE: None},
    "es": {GrammaticalGender.MASCULINE: None, GrammaticalGender.NEUTRAL: "masculine",
           GrammaticalGender.FEMININE: "feminine"},
    "sv": {**_GENDERS, GrammaticalGender.MASCULINE: None},
}
#: sl cardinals: onp's masculine is the bare counting form «ena», «dve», «tri», which numtag
#: writes as the feminine; the masculine ordinal «prvi» is numtag's masculine.
#: bg cardinals: the bare counting form is the neuter «едно», «две».
#: lb cardinals: the bare counting form is «eent», the masculine of a noun is «een»; the masculine ordinal is «éischten»
_LANG_CARDINAL_GENDERS = {
    "bg": {**_GENDERS, GrammaticalGender.MASCULINE: "neuter"},
    "lb": {**_GENDERS, GrammaticalGender.MASCULINE: None},
    "sl": {**_GENDERS, GrammaticalGender.MASCULINE: "feminine"},
}
_DECIMALS = {DigitPronunciation.DIGIT_BY_DIGIT: "digits", DigitPronunciation.FULL_NUMBER: "number"}

#: the languages that onp speaks with numtag alone, ahead of unicode-rbnf
NUMTAG_WRITERS = frozenset({"ast", "az", "bg", "bn", "ca", "cs", "da", "de", "el", "en", "es", "et", "eu", "fa", "fi", "fr", "fy", "gl", "he", "hi", "hr", "hu", "id", "it", "ko", "lb", "lt", "lv", "ms", "mwr", "nb", "ne", "nn", "oc", "pl", "pt", "ro", "ru", "sk", "sl", "sv", "sw", "tr", "uk", "vi"})

#: the writers whose ordinal that numtag refuses has no unicode-rbnf reading either: unicode-rbnf
#: gives id and ms «kenol» and «negatif ketiga» for 0 and -3, against the cardinals «nol» and «minus tiga»,
#: and bg the cardinal «нула» for 0
NUMTAG_ONLY_ORDINALS = frozenset({"bg", "id", "ms"})

#: the writers whose negative ordinal is the minus word and the numtag ordinal: unicode-rbnf writes the
#: el neuter «όγδο» for «όγδοο»
NUMTAG_MINUS_ORDINALS = frozenset({"el"})


def _digit_string(value: Union[int, float, Decimal]) -> str:
    """The canonical digit string of ``value``: "21", "-2.5"."""
    if isinstance(value, int):
        return str(value)
    text = format(Decimal(repr(value)) if isinstance(value, float) else value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def spell_number(value: Union[int, float, Decimal], lang: str, *, ordinal: bool = False,
                 digits: Optional[DigitPronunciation] = None,
                 gender: Optional[GrammaticalGender] = None, case: Optional[str] = None,
                 scale: Optional[Scale] = None, places: Optional[int] = None,
                 scientific: bool = False) -> Optional[str]:
    """The best spelling of a finite ``value`` in ``lang``, or None where numtag refuses it.

    numtag raises ValueError for a value above the language maximum and for an
    ordinal that the language cannot write; the caller then reads the value
    its own way.
    """
    base = lang.replace("_", "-").partition("-")[0].lower()
    genders = (not ordinal and _LANG_CARDINAL_GENDERS.get(base)) or _LANG_GENDERS.get(base, _GENDERS)
    try:
        return spell(_digit_string(value), lang,
                     form=SpokenForm.ORDINAL if ordinal else SpokenForm.CARDINAL,
                     gender=gender and genders[gender], case=case, scale=scale and Scale(scale).value,
                     places=places, scientific=scientific,
                     decimals=digits and _DECIMALS[digits])[0].text
    except ValueError:
        return None


#: languages whose numtag fraction forms are worse than onp's: TigreGotico/numtag#696
_OWN_FRACTIONS = frozenset({"kab"})


def spell_fraction(fraction: str, lang: str, scale: Optional[Scale] = None) -> Optional[str]:
    """The spelling of a "n/d" string in ``lang``.

    None where numtag has no writer or no fraction form for ``lang``, and for
    a zero denominator; the caller then reads the fraction its own way.
    """
    if lang.replace("_", "-").partition("-")[0].lower() in _OWN_FRACTIONS:
        return None
    numerator, _, denominator = fraction.partition("/")
    try:  # the parts as int() reads them: spaces, a plus sign, any Unicode digits
        fraction = f"{int(numerator)}/{int(denominator)}"
    except ValueError:
        pass
    try:
        return spell(fraction, lang, scale=scale and Scale(scale).value)[0].text
    except ValueError:
        return None
