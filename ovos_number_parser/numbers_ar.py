"""Number tools for Modern Standard Arabic and its major spoken lects.

Pronunciation defaults to the masculine nominative citation forms (the forms
used for counting in the abstract, e.g. ``خمسون``, ``اثنان``). Connected
speech governs numerals into the oblique (genitive/accusative) case instead
(``خمسين``, ``اثنين``); pass ``case="oblique"`` to ``pronounce_number_ar`` to
get those forms, see that function's docstring for the closed set of words
this affects and the grammar reference. Extraction accepts both genders and
both cases as input, since Arabic numerals 3-10 take the opposite gender of
the counted noun (gender polarity), both nominative and oblique dual/plural
case endings (``اثنان``/``اثنين``, ``عشرون``/``عشرين``), Western (0-9),
Eastern Arabic-Indic (٠-٩) and Persian/Urdu (۰-۹) digits, and numbers
written immediately adjacent to punctuation (``٢٠٢٤،``, ``25.``).

``resolve_ar_lang`` maps BCP-47 and ISO 639-3 Arabic language codes (the
literary standard and its major spoken lects) to this engine and to each
lect's default register -- see its docstring for the code table and
citations.

Every member of the macrolanguage ``ara`` is served. The SIL ISO 639-3
macrolanguage mappings page,
https://iso639-3.sil.org/code_tables/macrolanguage_mappings/data, lists 30
individual languages under "ara" (Arabic): aao Algerian Saharan Arabic, abh
Tajiki Arabic, abv Baharna Arabic, acm Mesopotamian Arabic, acq Ta'izzi-Adeni
Arabic, acw Hijazi Arabic, acx Omani Arabic, acy Cypriot Arabic, adf Dhofari
Arabic, aeb Tunisian Arabic, aec Saidi Arabic, afb Gulf Arabic, ajp South
Levantine Arabic, apc Levantine Arabic, apd Sudanese Arabic, arb Standard
Arabic, arq Algerian Arabic, ars Najdi Arabic, ary Moroccan Arabic, arz
Egyptian Arabic, auz Uzbeki Arabic, avl Eastern Egyptian Bedawi Arabic, ayh
Hadrami Arabic, ayl Libyan Arabic, ayn Sanaani Arabic, ayp North Mesopotamian
Arabic, pga Sudanese Creole Arabic, shu Chadian Arabic, ssh Shihhi Arabic. A
lect with no table in ``AR_LECT_FORMS`` speaks the literary words in the
oblique register.
"""

import re
from functools import lru_cache

from linguatag import closest_lang
from ovos_number_parser.util import convert_to_mixed_fraction, scientific_parts

_AR_SEPARATOR = " و"  # the conjunction attaches to the following word

# Arabic-Indic and Persian (extended Arabic-Indic) digits, decimal/thousands
# separators, hamza/taa normalization and diacritics stripping used to match
# typed variants
_NORM_TABLE = {ord(e): w for e, w in zip("٠١٢٣٤٥٦٧٨٩", "0123456789")}
# Persian / Urdu digits (U+06F0..U+06F9) carry the same values as 0-9
_NORM_TABLE.update({ord(e): w for e, w in zip("۰۱۲۳۴۵۶۷۸۹", "0123456789")})
_NORM_TABLE[ord("٫")] = "."  # Arabic decimal separator
_NORM_TABLE[ord("٬")] = None  # Arabic thousands separator
_NORM_TABLE[ord("أ")] = "ا"
_NORM_TABLE[ord("إ")] = "ا"
_NORM_TABLE[ord("آ")] = "ا"
_NORM_TABLE[ord("ى")] = "ي"
_NORM_TABLE[ord("ـ")] = None  # tatweel
for _c in range(0x064B, 0x0653):  # tashkeel (fathatan .. sukun)
    _NORM_TABLE[_c] = None
_NORM_TABLE[0x0670] = None  # superscript alef
# ة is typed as ه so often that the two are one letter here, except in the
# hundred مية, which ميه spells too. English Wiktionary gives ميه as an Egyptian
# spelling of مية mayya "water"; the SADA transcripts ("SADA - SBA & SDAIA Audio
# Dataset for Arabic", 2023, transcribed by hand) write it for the hundred
# after a unit word 30 times ("خمس ميه"), before و and a number 56 times ("ميه
# وخمسين") and before a scale word or unit 18 times ("ميه الف"). Both
# spellings are one word, read by the context rules of _HOMOGRAPHS_AR.
_TAA_MARBUTA_RE = re.compile(r"(?<!مي)ة")
_MEEH_RE = re.compile(r"(?<=مي)ه(?!\w)")


def _normalize_ar(text: str) -> str:
    text = _TAA_MARBUTA_RE.sub("ه", text.translate(_NORM_TABLE))
    return _MEEH_RE.sub("ة", text)


# ---------------------------------------------------------------------------
# dialect / language-code resolution
# ---------------------------------------------------------------------------

# ISO 639-3 codes for Arabic varieties routed to this engine, mapped to their
# default pronunciation register. The literary standard (macrolanguage code
# ``ar`` and its individual-language code ``arb``) keeps this module's
# original nominative citation forms as the default; every spoken lect
# defaults to the oblique case instead.
#
# A grammar stands behind that default for four lects only, each giving the
# ‑een/‑iin forms and no ‑aan/‑uun forms: Hijazi (Omar 1975, "itneen",
# "talaatiin"), Gulf (Qafisheh 1970, "'iθneen"), Egyptian (Dirr 1904,
# "etnen, itnen") and Najdi (Ingham 1994, p. 56, "rajjālēn itnēn" two men);
# see AR_LECT_FORMS for the full references. For Levantine, Mesopotamian,
# Moroccan, Tunisian and Libyan no grammar has been read, and the default is
# extrapolated from those four.
#
# Code meanings: ISO 639-3 code table, https://iso639-3.sil.org/code_tables/639/data
AR_DIALECT_DEFAULT_CASE = {
    "ar": "nominative",   # BCP-47/ISO 639-1 macrolanguage code
    "arb": "nominative",  # Standard Arabic (Modern Standard Arabic)
    "ars": "oblique",     # Najdi Arabic
    "acw": "oblique",     # Hijazi Arabic
    "afb": "oblique",     # Gulf Arabic
    "arz": "oblique",     # Egyptian Arabic
    "apc": "oblique",     # Levantine Arabic
    # South Levantine Arabic: retired and merged into apc on 2023-01-20
    # (ISO 639-3 change request 2022-006); still accepted as input
    "ajp": "oblique",
    "acm": "oblique",     # Mesopotamian Arabic (Iraqi)
    "ary": "oblique",     # Moroccan Arabic
    "aeb": "oblique",     # Tunisian Arabic
    "ayl": "oblique",     # Libyan Arabic
    "aao": "oblique",     # Algerian Saharan Arabic
    "abh": "oblique",     # Tajiki Arabic
    "abv": "oblique",     # Baharna Arabic
    "acq": "oblique",     # Ta'izzi-Adeni Arabic
    "acx": "oblique",     # Omani Arabic
    "acy": "oblique",     # Cypriot Arabic
    "adf": "oblique",     # Dhofari Arabic
    "aec": "oblique",     # Saidi Arabic
    "apd": "oblique",     # Sudanese Arabic
    "arq": "oblique",     # Algerian Arabic
    "auz": "oblique",     # Uzbeki Arabic
    "avl": "oblique",     # Eastern Egyptian Bedawi Arabic
    "ayh": "oblique",     # Hadrami Arabic
    "ayn": "oblique",     # Sanaani Arabic
    "ayp": "oblique",     # North Mesopotamian Arabic
    "pga": "oblique",     # Sudanese Creole Arabic
    "shu": "oblique",     # Chadian Arabic
    "ssh": "oblique",     # Shihhi Arabic
}


@lru_cache(maxsize=4096)
def resolve_ar_lang(lang: str):
    """
    Resolve a BCP-47 or ISO 639-3 language code to this Arabic engine's
    default pronunciation register.

    Accepts the macrolanguage code (``ar``), BCP-47 forms built on it
    (``ar-SA``, ``ar-EG``, ``ar-x-...``), and the ISO 639-3 codes for the
    individual language and lects this engine serves (``arb``, ``ars``,
    ``acw``, ``afb``, ``arz``, ``apc``, ``ajp``, ``acm``, ``ary``, ``aeb``,
    ``ayl``), matched case-insensitively on the primary subtag.

    Args:
        lang (str): a BCP-47 or ISO 639-3 language code.
    Returns:
        (str) or (None): ``"nominative"`` or ``"oblique"``, the lect's
                         default register, or None if ``lang`` does not name
                         an Arabic variety this engine serves.
    """
    return AR_DIALECT_DEFAULT_CASE.get(closest_lang(lang.strip(), AR_DIALECT_DEFAULT_CASE))


# Gender. A cardinal takes the form that goes with the gender of the counted
# noun, and the rule differs by range:
#
# - 1 and 2 agree with the noun (واحد/واحدة, اثنان/اثنتان). Ryding, "A
#   Reference Grammar of Modern Standard Arabic" (Cambridge UP, 2005), ch. 15
#   section 1.2: 'The numeral "two" has both feminine and masculine forms and
#   it also inflects for case.' English Wikipedia, "Arabic grammar",
#   Numerals: "The numerals 1 and 2 are adjectives. Thus they follow the noun
#   and agree with gender."
# - 3 to 10 take reverse agreement (gender polarity): a masculine noun takes
#   the form with ة (ثلاثة), a feminine noun the form without it (ثلاث).
#   Ryding ch. 15 section 1.3: "if the singular noun is masculine, the
#   numeral will have the feminine marker taa3 marbuuTa, and if the singular
#   noun is feminine, the numeral will be in the masculine form." W. Wright,
#   "A Grammar of the Arabic Language", 3rd ed. (1896), vol. 1 section 319:
#   "The cardinal numbers from 3 to 10 take the fem. form, when the objects
#   numbered are of the masc. gender; and conversely, the masc. form, when
#   the objects numbered are fem."
# - Feminine eight is ثمان (Ryding ch. 15 section 1.3 table, "thamaanin"; its
#   note 5: "nominative and genitive have identical form: thamaan-in").
_ONES_AR = ["صفر", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة",
            "ستة", "سبعة", "ثمانية", "تسعة", "عشرة"]
_ONES_FEM_AR = ["", "واحدة", "اثنتان", "ثلاث", "أربع", "خمس",
                "ست", "سبع", "ثمان", "تسع", "عشر"]
# 11 to 19 with a feminine noun. In 11 and 12 both parts agree with the noun;
# in 13 to 19 the unit is reversed and عشرة agrees. Ryding ch. 15 section
# 1.4: "both components of the compound numerals eleven and twelve agree
# with the counted noun in gender"; section 1.5: "the first part of the
# compound number shows gender polarity with the counted noun, while the
# second part of the compound number shows direct gender agreement with the
# counted noun". Ryding's section 1.5 table gives the feminine eighteen as
# "thamaaniy-a cashrat-a" (ثماني عشرة). Twelve is the only teen with a case
# form: Wikipedia "Arabic grammar" table, feminine nominative اثنتا عشرة,
# feminine oblique اثنتي عشرة; Arabic Wikipedia "العدد والمعدود", table of
# compound numbers, "اثنتا/اثنتي عشرة".
_TEENS_FEM_AR = {11: "إحدى عشرة", 12: "اثنتا عشرة", 13: "ثلاث عشرة",
                 14: "أربع عشرة", 15: "خمس عشرة", 16: "ست عشرة",
                 17: "سبع عشرة", 18: "ثماني عشرة", 19: "تسع عشرة"}
_TWELVE_FEM_OBLIQUE_AR = "اثنتي عشرة"

_CASES_AR = ("nominative", "oblique", "genitive", "accusative")


def _resolve_case_ar(case) -> str:
    """The register a case name selects: "nominative" or "oblique".

    None selects the nominative. "genitive" and "accusative" select the
    oblique, which is the genitive and the accusative together (Ryding
    ch. 15 section 1.4: twelve "shows two case inflections, nominative and
    genitive-accusative"). Any other value raises ValueError.
    """
    if case is None or case == "nominative":
        return "nominative"
    if case in ("oblique", "genitive", "accusative"):
        return "oblique"
    raise ValueError("Arabic case must be one of None, "
                     + ", ".join(repr(c) for c in _CASES_AR)
                     + f"; got {case!r}")


def _is_feminine_ar(gender) -> bool:
    """True for the feminine, False for the masculine; ValueError otherwise.

    Arabic has two genders. ``GrammaticalGender`` is a str enum, so the plain
    strings "masculine" and "feminine" are accepted too.
    """
    if gender is None or gender == "masculine":
        return False
    if gender == "feminine":
        return True
    raise ValueError("Arabic gender must be masculine or feminine; "
                     f"got {gender!r}")
_TENS_AR = {20: "عشرون", 30: "ثلاثون", 40: "أربعون", 50: "خمسون",
            60: "ستون", 70: "سبعون", 80: "ثمانون", 90: "تسعون"}
# 300-900 are written fused: feminine unit + مئة
_HUNDREDS_AR = {100: "مئة", 200: "مئتان", 300: "ثلاثمئة", 400: "أربعمئة",
                500: "خمسمئة", 600: "ستمئة", 700: "سبعمئة",
                800: "ثمانمئة", 900: "تسعمئة"}

# singular / dual / plural (3-10) of the scale words. Ryding ch. 15 section
# 1.9 (p. 350): "The word for thousand in Arabic is 'alf plural 'aalaaf";
# p. 155: "million/s milyuun/malaayiin". English Wiktionary, مليار, Arabic:
# "billion (10^9)", borrowed from French milliard. No source read gives
# تريليون; English Wiktionary has no Arabic entry for it.
_SCALES_AR = [
    (1000, "ألف", "ألفان", "آلاف"),
    (1000000, "مليون", "مليونان", "ملايين"),
    (1000000000, "مليار", "ملياران", "مليارات"),
    (1000000000000, "تريليون", "تريليونان", "تريليونات"),
]

# English Wiktionary, سالب, Arabic noun: "(mathematics) negative (of a
# number)", with "سَالِبُ وَاحِدٍ" "negative one"; فاصلة: "decimal point".
# Ryding ch. 14 section 5 (p. 326): "maa laa nihaayat-a infinity ('that
# which has no end')".
_MINUS_AR = "سالب"
_DECIMAL_AR = "فاصلة"
_INFINITY_AR = "ما لا نهاية"

# fraction nouns: denominator -> (singular, dual, plural). Ryding ch. 15
# section 3.1 (p. 360): "a half niSf/'anSaaf", "a third thulth/'athlaath",
# "a fourth, a quarter rubc/'arbaac".
_FRACTIONS_AR = {
    2: ("نصف", "نصفان", "أنصاف"),
    3: ("ثلث", "ثلثان", "أثلاث"),
    4: ("ربع", "ربعان", "أرباع"),
    5: ("خمس", "خمسان", "أخماس"),
    6: ("سدس", "سدسان", "أسداس"),
    7: ("سبع", "سبعان", "أسباع"),
    8: ("ثمن", "ثمنان", "أثمان"),
    9: ("تسع", "تسعان", "أتساع"),
    10: ("عشر", "عشران", "أعشار"),
}

# ordinal stems (without the article); 1 is irregular, 1 in compounds is حادي
_ORDINAL_STEMS_AR = {1: "أول", 2: "ثاني", 3: "ثالث", 4: "رابع", 5: "خامس",
                     6: "سادس", 7: "سابع", 8: "ثامن", 9: "تاسع", 10: "عاشر"}
_ORDINAL_COMPOUND_UNIT_AR = {1: "حادي", 2: "ثاني", 3: "ثالث", 4: "رابع",
                             5: "خامس", 6: "سادس", 7: "سابع", 8: "ثامن",
                             9: "تاسع"}
# Ordinals are adjectives and agree with the noun in gender, with no
# polarity. Ryding ch. 15 section 2: "Ordinal numerals are essentially
# adjectives. They usually follow the noun that they modify and agree with it
# in gender"; section 2.1: 'The Arabic words for "first" are 'awwal (m.) and
# 'uulaa (f.).' Wikipedia "Arabic grammar", Ordinal numerals, lists the
# feminine of each, أولى to عاشرة. Arabic Wikipedia "العدد والمعدود", section
# الصياغة على وزن (فاعل), rule 2: in compound and conjoined ordinals أحد/إحدى
# and واحد/واحدة become الحادي and الحادية; rule 3: the ordinal keeps the
# gender of what it counts, "عدا ألفاظ العقود والمئة والألف فهي ثابتة على
# صورة واحدة" (except the tens, the hundred and the thousand, which keep one
# form).
_ORDINAL_STEMS_FEM_AR = {1: "أولى", 2: "ثانية", 3: "ثالثة", 4: "رابعة",
                         5: "خامسة", 6: "سادسة", 7: "سابعة", 8: "ثامنة",
                         9: "تاسعة", 10: "عاشرة"}
_ORDINAL_COMPOUND_UNIT_FEM_AR = {**{u: _ORDINAL_STEMS_FEM_AR[u]
                                    for u in range(2, 10)}, 1: "حادية"}


# ---------------------------------------------------------------------------
# pronunciation
# ---------------------------------------------------------------------------

def _oblique(word: str) -> str:
    """
    Oblique (genitive/accusative) form of a nominative dual or sound
    masculine plural word, formed by replacing the nominative ending
    (spelled ``ـان``/``ـون``) with the oblique ending (spelled ``ـين``).

    This single substitution covers every closed set this module's oblique
    register touches: the duals (``اثنان`` -> ``اثنين``, ``مئتان`` ->
    ``مئتين``, ``ألفان`` -> ``ألفين``, ``مليونان`` -> ``مليونين``, the
    fraction duals ``نصفان`` -> ``نصفين`` ...) and the tens (``خمسون`` ->
    ``خمسين``), since both endings are two letters long. Citation: Karin C.
    Ryding, "A Reference Grammar of Modern Standard Arabic" (Cambridge
    University Press, 2005), section 9.2 (the dual, -ān/-ayn) and section
    9.5.2 (the sound masculine plural / tens, -ūn/-īn).
    """
    return word[:-2] + "ين"


def _cardinal_two_digit_ar(number: int, case: str = "nominative",
                           feminine: bool = False) -> str:
    """0-99; units come before tens.

    ``case="oblique"`` inflects the dual of two (اثنان -> اثنين, in a units
    slot), the tens (عشرون -> عشرين), and the dual embedded in twelve
    (اثنا عشر -> اثني عشر, Ryding section 9.2: the compound declines in its
    first element only, عشر itself never changes). 11 (أحد عشر) is a fixed
    compound outside those closed sets and is not inflected in either case.

    ``feminine`` selects the forms for a feminine counted noun (see
    ``_ONES_FEM_AR`` and ``_TEENS_FEM_AR``). The tens have no gender; in 21
    to 99 the unit takes the gender its own range takes. Ryding ch. 15
    section 1.6: the tens "do not show any gender distinctions"; section
    1.6.3.1: 'The numeral "one" shows straight gender agreement with the
    noun'; section 1.6.3.2: the units three to nine "show reverse gender
    with the counted noun". Wikipedia "Arabic grammar": 20 to 99 show
    "agreement in gender with the numerals 1 and 2, and polarity for
    numerals 3–9".
    """
    ones = _ONES_FEM_AR if feminine else _ONES_AR
    if number == 0:
        return _ONES_AR[0]
    if number <= 10:
        if number == 2 and case == "oblique":
            return _oblique(ones[2])
        return ones[number]
    if feminine and number < 20:
        if number == 12 and case == "oblique":
            return _TWELVE_FEM_OBLIQUE_AR
        return _TEENS_FEM_AR[number]
    if number == 11:
        return "أحد عشر"
    if number == 12:
        return "اثني عشر" if case == "oblique" else "اثنا عشر"
    if number < 20:
        return _ONES_AR[number - 10] + " عشر"
    tens, unit = divmod(number, 10)
    tens_word = _TENS_AR[tens * 10]
    if case == "oblique":
        tens_word = _oblique(tens_word)
    if unit == 0:
        return tens_word
    unit_word = _oblique(ones[2]) if unit == 2 and case == "oblique" \
        else ones[unit]
    return unit_word + _AR_SEPARATOR + tens_word


def _cardinal_three_digit_ar(number: int, case: str = "nominative",
                             feminine: bool = False) -> str:
    """0-999. The hundred word has one form for either gender, and the gender
    reaches the part after it: 103 with a feminine noun is مئة وثلاث.

    Arabic Wikipedia "العدد والمعدود", classification table: the powers of
    ten "لا تتغير" (do not change) for gender, and a conjoined number
    "يتبع العدد الأخير" (follows its last number). Wikipedia "Arabic
    grammar" gives the feminine "wa-thalāthun wa-sittūna sanatan" after
    "thamānī mi'atin" in 94,863 years.
    """
    if number < 100:
        return _cardinal_two_digit_ar(number, case, feminine)
    hundreds, rest = divmod(number, 100)
    result = _HUNDREDS_AR[hundreds * 100]
    if hundreds == 2 and case == "oblique":
        result = _oblique(result)
    if rest:
        result += _AR_SEPARATOR + _cardinal_two_digit_ar(rest, case, feminine)
    return result


def _cardinal_ar(number: int, case: str = "nominative",
                 feminine: bool = False, construct: bool = True) -> str:
    """Any whole number. The count before a scale word counts that word,
    which is masculine (ألف, مليون ...), so it stays masculine whatever the
    counted noun; only the last group below a thousand takes ``feminine``.
    Wikipedia "Arabic grammar": "thalāthatu ālāfin" 3,000; "iṯnā ‘ašara
    alfan wa-mi'atāni wa-thnatāni wa-‘ishrūna sanatan" 12,222 years.

    A count ending in the dual two hundred is in construct with the scale
    word after it and drops the dual's ن: 200,000 is مئتا ألف, and مئتي ألف
    in the oblique. English Wiktionary, مئة, Arabic declension table, dual
    construct: nominative "مِئَتَا miʔatā", accusative and genitive "مِئَتَيْ
    miʔatay". ``construct=False`` keeps the full dual, for the lect tables,
    which give the hundreds as words of their own.

    The scale word after a count of 11 to 99 is written ألف, though grammar
    puts it in the accusative, ألفًا (Wikipedia, above: "iṯnā ‘ašara alfan").
    That ending is the indefinite accusative, and this module writes no
    indefinite case ending on any word: case shows only in the endings of
    the dual and the sound masculine plural (see ``_oblique``).
    """
    if number < 1000:
        return _cardinal_three_digit_ar(number, case, feminine)
    parts = []
    remainder = number
    for value, singular, dual, plural in reversed(_SCALES_AR):
        count, remainder = divmod(remainder, value)
        if not count:
            continue
        if count == 1:
            parts.append(singular)
        elif count == 2:
            parts.append(_oblique(dual) if case == "oblique" else dual)
        elif 3 <= count <= 10:
            # scale nouns are masculine, so 3-10 take the ة-marked numeral
            parts.append(_ONES_AR[count] + " " + plural)
        else:
            words = _cardinal_ar(count, case, construct=construct)
            if construct and count % 1000 == 200:
                words = words[:-1]
            parts.append(words + " " + singular)
    if remainder:
        parts.append(_cardinal_three_digit_ar(remainder, case, feminine))
    return _AR_SEPARATOR.join(parts)


# ---------------------------------------------------------------------------
# lect cardinal forms
# ---------------------------------------------------------------------------

# A lect does not say the literary cardinal. Where this module composes
# "خمسة عشر" for 15, Jidda and Abu Dhabi both say "خمسطعش" and Cairo says
# "خمستاشر"; where it composes "ثلاثمئة", Jidda says "تلتمية" and Abu Dhabi
# "ثلاثمية". A table below gives, for one lect, the word it uses for a value,
# and only the values whose word differs from the literary form -- this module
# still composes the number, so a table names words and never arithmetic.
#
# Keyed by the ISO 639-3 code of the individual Arabic language, which is what
# a caller passes as lang (acw, afb, arz, ars); the macrolanguage
# code ar and the literary arb have no table and keep the literary
# words, and so does any lect no source has been read for. A value no source
# gives for a lect keeps its literary word in that lect's table too.
#
# Every form is quoted from a published grammar with its page. The Arabic
# spelling of each is the form written in modern transcripts, counted
# whole-word with an optional attached article or conjunction, with that count
# beside it; the tokenisation is named because the defensible ones differ by
# more than a factor of two on the same spelling, and an unstated method makes
# a correct count indistinguishable from a wrong one.
AR_LECT_FORMS = {
    # Hijazi Arabic (urban Jidda). Source: Margaret K. Omar, Saudi Arabic Basic Course: Urban Hijazi Dialect,
    # Foreign Service Institute, 1975.
    "acw": {
        2: "اتنين",           # Omar 1975 p. 59 itneen; SADA n=79
        3: "تلاتة",           # Omar 1975 p. 59 talaata; SADA n=69
        8: "تمنية",           # Omar 1975 p. 59 tamanya; SADA n=12
        11: "إحدعش",          # Omar 1975 p. 59 iHda9š; SADA n=22
        12: "اتنعش",          # Omar 1975 p. 59 itna9š; SADA n=1
        13: "تلاطعش",         # Omar 1975 p. 68 talaṭṭa9š; SADA n=1
        14: "اربعطعش",        # Omar 1975 p. 68 arba9ṭa9š; SADA n=12
        15: "خمسطعش",         # Omar 1975 p. 68 xamasṭa9š; SADA n=36
        16: "سطعش",           # Omar 1975 p. 68 siṭṭa9š; SADA n=5
        17: "سبعطعش",         # Omar 1975 p. 68 saba9ṭa9š; SADA n=28
        18: "تمنطعش",         # Omar 1975 p. 68 tamanṭa9š; SADA n=2
        19: "تسعطعش",         # Omar 1975 p. 68 tisa9ṭa9š; SADA n=11
        30: "تلاتين",         # Omar 1975 p. 68 talaatiin; SADA n=26
        80: "تمانين",         # Omar 1975 p. 68 tamaniin; SADA n=14
        100: "مية",           # Omar 1975 p. 68 miyya; SADA n=2154
        200: "ميتين",         # Omar 1975 p. 69 miyyateen, "a common alternate form is /miiteen/"; SADA n=800
        300: "تلتمية",        # Omar 1975 p. 69 talatmiyya; SADA n=13
        400: "اربعمية",       # Omar 1975 p. 69 arba9miyya; SADA n=70
        500: "خمسمية",        # Omar 1975 p. 69 xamsmiyya; SADA n=514
        600: "ستمية",         # Omar 1975 p. 69 sittmiyya; SADA n=37
        700: "سبعمية",        # Omar 1975 p. 69 sab9miyya; SADA n=79
        800: "تمنمية",        # Omar 1975 p. 69 tamanmiyya; SADA n=1
        900: "تسعمية",        # Omar 1975 p. 69 tis9miyya; SADA n=110
    },
    # Gulf Arabic (Abu Dhabi data). Source: Hamdi A. Qafisheh, Basic Gulf Arabic, Based on Colloquial Abu Dhabi
    # Arabic, University of Arizona, 1970, glossary.
    "afb": {
        11: "حدعش",           # Qafisheh 1970 p. 298 ḥdaʕʃ; SADA n=17
        12: "ثنعش",           # Qafisheh 1970 p. 305 θnaʕʃ; SADA n=2
        13: "ثلاطعش",         # Qafisheh 1970 p. 305 θalaṭṭaʕʃ; SADA n=8
        14: "اربعطعش",        # Qafisheh 1970 p. 293 'arbaʕṭaʕʃ; SADA n=12
        15: "خمسطعش",         # Qafisheh 1970 p. 306 xamsṭaʕʃ; SADA n=36
        16: "سطعش",           # Qafisheh 1970 p. 303 siṭṭaʕʃ; SADA n=5
        17: "سبعطعش",         # Qafisheh 1970 p. 302 sabaʕṭaʕʃ; SADA n=28
        18: "ثمنطعش",         # Qafisheh 1970 p. 305 θamanṭaʕʃ; SADA n=18
        19: "تسعطعش",         # Qafisheh 1970 p. 304 tisaʕṭaʕʃ; SADA n=11
        100: "مية",           # Qafisheh 1970 p. 301 miya; SADA n=2154
        200: "ميتين",         # Qafisheh 1970 p. 301 miyateen; SADA n=800
        300: "ثلاثمية",       # Qafisheh 1970 p. 305 θalaθmiya; SADA n=177
        400: "اربعمية",       # Qafisheh 1970 p. 293 'arbaʕmiya; SADA n=70
        500: "خمسمية",        # Qafisheh 1970 p. 306 xamsmiya; SADA n=514
        600: "ستمية",         # Qafisheh 1970 p. 303 sitmiya; SADA n=37
        700: "سبعمية",        # Qafisheh 1970 p. 302 sabaʕmiya; SADA n=79
        800: "ثمنمية",        # Qafisheh 1970 p. 305 θamanmiya; SADA n=16
        900: "تسعمية",        # Qafisheh 1970 p. 304 tisiʕmiya; SADA n=110
    },
    # Eastern Province Saudi Arabic, shipped under the Najdi code. Only 12, 100 and the spoken half نص
    # (_SPOKEN_HALF_LOOKUP) come from a Najdi source: Bruce Ingham, Najdi Arabic: Central Arabian, John
    # Benjamins, 1994, quoted from Google Books search-inside snippets of its preview (book id
    # t1W7sEB_Kg8C), whose text layer drops the underline and underdot of the transcription ("talat" is
    # ṯalāṯ; p. 14 lists the voiceless dental fricative among the consonants); Ingham's p. 171 also
    # agrees on 300. Every other form is from the Eastern Province: Merrill Y. Van Wagoner et al.,
    # Spoken Arabic (Saudi), Spoken Language Services, 1977, a course whose dialogues are set in Dhahran,
    # read on the page images of the archive.org scan. The teens are written with ط after Habaka J.
    # Feghali, Gulf Arabic: The Dialects of Kuwait, Bahrain, Qatar, UAE, and Oman, Dunwoody Press, 2008,
    # p. 57: "it is very common in all Gulf dialects to realize the //-t-// in numbers 13 to 19 as an
    # emphatic //-ṭ-//, e.g., //θamanṭaʕʃar// eighteen". No source prints these numerals in Arabic
    # script; each spelling below transcribes the cited form letter for letter.
    "ars": {
        11: "احدعش",          # Van Wagoner 1977 p. 135 iHdaʿsh
        12: "ثنعش",           # Ingham 1994 p. 56 "tnaʻaš rajjāl" twelve men; Van Wagoner p. 135 ithnaʿsh
        13: "ثلاثطعش",        # Van Wagoner 1977 p. 135 thalaat taʿsh
        14: "اربعطعش",        # Van Wagoner 1977 p. 135 arbaʿ taʿsh
        15: "خمسطعش",         # Van Wagoner 1977 p. 135 khams taʿsh
        16: "ستطعش",          # Van Wagoner 1977 p. 135 sitt taʿsh
        17: "سبعطعش",         # Van Wagoner 1977 p. 135 sabiʿ taʿsh
        18: "ثمانطعش",        # Van Wagoner 1977 p. 135 thimaan taʿsh
        19: "تسعطعش",         # Van Wagoner 1977 p. 135 tisʿ taʿsh
        100: "مية",           # Ingham 1994 p. 56 "myat rajjāl" a hundred men; Van Wagoner p. 136 miya
        200: "ميتين",         # Van Wagoner 1977 p. 136 miyatayn
        300: "ثلاث مية",      # Van Wagoner 1977 p. 136 thalaath miya; Ingham 1994 p. 171 "talat imyat iryāl"
        400: "اربع مية",      # Van Wagoner 1977 p. 136 arbaʿ miya
        500: "خمس مية",       # Van Wagoner 1977 p. 136 khams miya
        600: "ست مية",        # Van Wagoner 1977 p. 136 sitt miya
        700: "سبع مية",       # Van Wagoner 1977 p. 136 sabiʿ miya
        800: "ثمان مية",      # Van Wagoner 1977 p. 136 thimaan miya
        900: "تسع مية",       # Van Wagoner 1977 p. 136 tisiʿ miya
    },
    # Egyptian Arabic (Cairene). Source: Adolf Dirr, Colloquial Egyptian Arabic Grammar, for the Use of
    # Tourists, tr. W. H. Lyall, 1904, pp. 24 and 26.
    "arz": {
        2: "اتنين",           # Dirr 1904 p. 24 etnén; masc 567, sada 79
        3: "تلاتة",           # Dirr 1904 p. 24 telátä; sada 69, omni 88, masc 385 as تلاته
        8: "تمانية",          # Dirr 1904 p. 24 temányä; omni 69, sada 21, masc 10 as تمانيه
        11: "حداشر",          # Dirr 1904 p. 26 ḥaddášar; masc 11, sada 7, omni 17
        12: "اتناشر",         # Dirr 1904 p. 26 etnášar; masc 76, omni 34, sada 5
        13: "تلتاشر",         # Dirr 1904 p. 26 telatášar; masc 11, sada 2. masc writes the syncopated تلتاشر 11 and تلاتاشر 0, so the syncopated form ships
        14: "اربعتاشر",       # Dirr 1904 p. 26 arbaḥtášar; masc 10, omni 13, sada 5
        15: "خمستاشر",        # Dirr 1904 p. 26 ḫamastášar; omni 68, sada 12, masc 6
        16: "ستاشر",          # Dirr 1904 p. 26 sittášar; masc 8, sada 4, omni 2
        17: "سبعتاشر",        # Dirr 1904 p. 26 sab'atášar; sada 14, omni 6, masc 5
        18: "تمنتاشر",        # Dirr 1904 p. 26 temantášar; masc 4, omni 4, sada 2
        19: "تسعتاشر",        # Dirr 1904 p. 26 tis'atášar; masc 5, omni 3, sada 0
        30: "تلاتين",         # Dirr 1904 p. 26 telátín; omni 91, sada 26, masc 25
        80: "تمانين",         # Dirr 1904 p. 26 tamánín; omni 37, masc 22, sada 14
        100: "مية",           # Dirr 1904 p. 26 míya; sada 2154, omni 200, masc 950 as ميه
        200: "ميتين",         # Dirr 1904 p. 26 mítén; sada 800, masc 47, omni 41
        300: "تلتمية",        # Dirr 1904 p. 26 tultêmíya; sada 13, omni 3, masc 22 as تلتميه
        400: "ربعمية",        # Dirr 1904 p. 26 rub'êmíyä; sada 9, omni 3, masc 3 as ربعميه
        500: "خمسمية",        # Dirr 1904 p. 26 ḫumsêmíyä; sada 514, omni 8, masc 10 as خمسميه
        600: "ستمية",         # Dirr 1904 p. 26 suttêmíyä; sada 37, omni 3 as ستميه, masc 5 as ستميه
        700: "سبعمية",        # Dirr 1904 p. 26 sub'êmíyä; sada 79, omni 3, masc 8 as سبعميه
        800: "تمنمية",        # Dirr 1904 p. 26 tumnêmíyä; thin: sada 1, omni 6 as تمنميه, masc 2 as تمنميه
        900: "تسعمية",        # Dirr 1904 p. 26 tus'êmíyä; sada 110, omni 5 as تسعميه, masc 10 as تسعميه
    },
    # Levantine Arabic (ISO 639-3 apc, which absorbed ajp). Sources, all read as raw wikitext:
    # (W) English Wikipedia "Levantine Arabic grammar", Numerals, revision 1368977674, a table that cites
    # Elihai 2011 pp. 57-59 and 107-108 and Brustad & Zuniga 2019 pp. 414-415; (B) English Wikibooks
    # "Levantine Arabic/Numbers", revision 4672979; (T) the English Wiktionary entries for the number
    # words (North Levantine apc, South Levantine ajp). The forms are written without vowel marks, as in
    # arz. The independent form of a unit is written, and the form before a noun only where a source
    # writes it: the hundreds and 11000-19000. The hundreds 400-900 are one word, like W's 300, with the
    # attributive unit and مية joined; B spaces them. A number no source gives keeps its literary word,
    # and so do 4-7, 9, 10, 20, 40, 50, 60, 70 and 90, which are spelled alike. No apc source gives a
    # million word, so the millions keep the literary word.
    "apc": {
        2: "تنين",            # W "تنين tnēn"; B "تنين tnēn"; T تنين apc and ajp {{apc-numeral|g=m|tr=tnēn|f=تنتين}}
        3: "تلاتة",           # W "تلاتة talāte (South), تلاتة tlēte (North)"; B "تلاتة tlāte (N) talāte (S)"
        8: "تمانية",          # W "تمانية tamānye (South), تمانة tmēne (North)"; B "تمانية / تمانة"; T تمانية ajp tamanye. The South spelling ships
        11: "حدعش",           # W "احدعش (i)ḥdaʕš"; B "حدعش ḥdaʕš"; T حدعش ajp, احدعش "alternative spelling of حدعش"
        12: "تنعش",           # W "تنعش tnaʕš"; B "تنعش tnaʕš"; T تنعش ajp {{ajp-IPA|tnaš}}
        13: "تلتعش",          # B "تلتّعش t(a)lattaʕš"; T تلتعش ajp {{ajp-numeral}} number box 13, "ثَلَاثَةَ عَشَرَ"
        14: "أربعتعش",        # B "أربعتش 'arbaʕtaʕš" (its Arabic cell drops the ع that its romanisation has); T أربعتعش ajp 14
        15: "خمستعش",         # B "خمستعش ḫamᵉstaʕš"; T خمستعش ajp 15
        16: "ستعش",           # B "ستّعش sittaʕš"; T ستعش ajp 16
        17: "سبعتعش",         # B "سبعتعش sabᵉʕtaʕš"; T سبعتعش ajp 17
        18: "تمنتعش",         # B "تمنتعش t(a)mantaʕš"; T تمنتعش ajp 18
        19: "تسعتعش",         # B "تسعتعش tisᵉʕtaʕš"; T تسعتعش ajp 19
        30: "تلاتين",         # W "تلاتين talatīn (South) / tlētīn (North)"; B "تلاتين t(a)lātīn"; T تلاتين apc and ajp
        80: "تمانين",         # B "تمانين t(a)mānīn"; T تمانين apc tmēnīn, ajp tamānīn
        100: "مية",           # W "مية miyye"; B "ميّة miyye"; T مية ajp head مِيّة
        200: "ميتين",         # W "ميتين mītēn"; B "ميتين mītēn"; T ميتين ajp
        300: "تلتمية",        # W "تلتمية t(a)lat-miyye"; B "تلت ميّة t(a)lat-miyye"; T تلتمية ajp
        400: "أربعمية",       # B "أربع ميّة 'arbaʕ-miyye": "attributive form + ميّة"; W attributive column "أربع ʾarbaʕ"
        500: "خمسمية",        # B pattern "attributive form + ميّة", "... 900"; W attributive column "خمس ḵams"
        600: "ستمية",         # B pattern; W attributive column "ست sitt"; B "ستّ sitt"
        700: "سبعمية",        # B pattern; W attributive column "سبع sabʕ"
        800: "تمنمية",        # B pattern; W attributive column "تمن taman/tman"; B "تمن"
        900: "تسعمية",        # B pattern; W attributive column "تسع tisʕ"
        3000: "تلتة آلاف",    # W "تلتة آلاف t(a)latt‿ālāf"; B "تلت آلاف t(a)lat t-ālāf"
        11000: "حدعشر ألف",   # W "إحدشر ألف ʾiḥdaʕšar ʾalf" (its Arabic cell drops the ع); B "11,000-999,000 are created with attributive form of the number followed by ألف", attributive 11 "حدعشر"
        12000: "تنعشر ألف",   # B attributive 12 "تنعشر tnaʕšar" + ألف
        13000: "تلتعشر ألف",  # B attributive 13 "تلتّعشر t(a)lattaʕšar" + ألف
        14000: "أربعتعشر ألف",  # B attributive 14 "أربعتشر 'arbaʕtaʕšar" (the ع is in its romanisation) + ألف
        15000: "خمستعشر ألف",   # B attributive 15 "خمستعشر ḫamᵉstaʕšar" + ألف
        16000: "ستعشر ألف",     # B attributive 16 "ستّعشر sittaʕšar" + ألف
        17000: "سبعتعشر ألف",   # B attributive 17 "سبعتعشر sabᵉʕtaʕšar" + ألف
        18000: "تمنتعشر ألف",   # B attributive 18 "تمنتعشر t(a)mantaʕšar" + ألف
        19000: "تسعتعشر ألف",   # B attributive 19 "تسعتعشر tisᵉʕtaʕšar" + ألف
    },
    # Moroccan Arabic (Darija). Source: the English Wiktionary Moroccan Arabic number entries, each a
    # {{number box|ary|N}} page with its {{ary-numeral}} line and its IPA, listed in the page
    # Appendix:Moroccan Arabic numerals (revision 75382086); the forms are written without vowel marks.
    # The entries give two words for 2, تنين and جوج; تنين is written, the one the entry for 22 uses. The
    # entries for 4 and 40 are ربعة and ربعين, with أربعة and أربعين as the alternative forms. A number with
    # no entry keeps its literary word, as do 5-7, 9, 10, 20, 50, 60, 70, 90, 1000, 2000 and the singular
    # million, which are spelled alike. The entry for مليون gives the plural ملاين, which the table does
    # not write: the millions above one keep the literary plural.
    "ary": {
        2: "تنين",            # ary تنين {{ary-numeral|head=تنِين|tr=tnīn}}; تنين وعشرين "tnīn u ʕašrīn" 22
        3: "تلاتة",           # ary تلاتة {{ary-numeral|tr=tlāta}}
        4: "ربعة",            # ary ربعة {{ary-numeral|tr=rabʕa|f=ربع}}; أربعة "alternative form of ربعة"
        8: "تمنية",           # ary تمنية {{ary-numeral|tr=tmanya|f=تمان}}
        11: "حداش",           # ary حداش {{ary-numeral|tr=ḥdāš}}
        12: "تناش",           # ary تناش {{ary-numeral|tr=tnāš}}
        13: "تلتاش",          # ary تلتاش {{ary-numeral|tr=tlattāš}}
        14: "ربعتاش",         # ary ربعتاش {{ary-numeral|tr=rbaʕtāš}}
        15: "خمستاش",         # ary خمستاش {{ary-numeral|head=خْمَستاش|tr=ḵmastāš}}
        16: "ستاش",           # ary ستاش {{ary-numeral|tr=sittāš}}
        17: "سبعتاش",         # ary سبعتاش {{ary-numeral|tr=sbaʕtāš}}
        18: "تمنتاش",         # ary تمنتاش {{ary-numeral|tr=tmantāš}}
        19: "تسعتاش",         # ary تسعتاش {{ary-numeral|tr=tsaʕtāš}}
        30: "تلاتين",         # ary تلاتين {{ary-numeral|tr=tlātīn}}
        40: "ربعين",          # ary ربعين {{ary-numeral|tr=rabʕīn}}; أربعين alternative
        80: "تمانين",         # ary تمانين {{ary-numeral|tr=tmānīn}}
        100: "مية",           # ary مية {{ary-numeral|head=مية|tr=myā|cons=مْيَة|constr=myat|cons2=مِية}}
        200: "ميتين",         # ary ميتين {{ary-numeral|head=مْيَتَيْن|head2=مْيَتِين|head3=مِيتِين}}
        300: "تلتمية",        # ary تلتمية {{ary-numeral|tr=taltimya}}
        400: "ربعمية",        # ary ربعمية {{ary-numeral|tr=rabʕamya}}
        500: "خمسمية",        # ary خمسمية {{ary-numeral|tr=xamsamya}}
        600: "ستمية",         # ary ستمية {{ary-numeral|tr=sittimya}}
        700: "سبعمية",        # ary سبعمية {{ary-numeral|tr=sabʕamya}}
        800: "تمنمية",        # ary تمنمية {{ary-numeral|tr=tamnamya}}
        900: "تسعمية",        # ary تسعمية {{ary-numeral|tr=tisʕamya}}
        10000: "عشر آلاف",    # ary عشر آلاف {{ary-numeral|tr=ʕašr ʔālāf}}
        100000: "مية ألف",    # ary مية ألف {{ary-numeral|tr=myat ʔalf}}
    },
    # Tunisian Arabic. Sources, read as raw wikitext: (N) English Wikipedia "Tunisian Arabic morphology",
    # Numerals, Cardinals, revision 1383344607, a table with the Arabic script of each number, citing Ben
    # Abdelkader 1977, "Peace Corps English-Tunisian Arabic Dictionary", and Biţuna 2011, "The Morpho-Syntax
    # of the Numeral in the Spoken Arabic of Tunis", Romano-Arabica 8-11, pp. 25-42; (M) English Wikipedia
    # "Tunisian Arabic", revision 1384869026, a paragraph on the numbers 11 to 19 "pronounced as one word"
    # with the suffix طاش, citing Gibson 2011, "Tunis Arabic". The forms are written without vowel marks.
    # Only the numbers N or M spell differently from the literary word have a row: 2, 3, 8, the tens and
    # 1000 and up are spelled like it, and N gives 500, 600 and 800 only by the pattern of 300, 400, 700
    # and 900, so they keep the literary word.
    "aeb": {
        11: "احداش",          # N "ḥdāc احداش"; M "احداش aḥdāš"
        12: "اثناش",          # N "ŧnāc اثناش"; M "اثناش θṇāš"
        13: "ثلطاش",          # M "ثلطّاش θlaṭṭāš"; N "ŧluṭṭāc ثلظّاش" (its Arabic has ظ, its romanisation ṭ)
        14: "أربعطاش",        # M "أربعطاش aṛbaʿṭāš"; N "arbaɛṭāc اربعطاش"
        15: "خمسطاش",         # N "xumsṭāc خمسطاش"; M "خمسطاش xmasṭāš"
        16: "سطاش",           # M "سطّاش sitṭāš"; N "sutṭāc سطّاش"
        17: "سبعطاش",         # N "sbaɛṭāc سبعطاش"; M "سبعطاش sbaʿṭāš"
        18: "ثمنطاش",         # N "ŧmanṭāc ثمنطاش"; M "ثمنطاش θmanṭāš"
        19: "تسعطاش",         # N "tsaɛṭāc تسعطاش"; M "تسعطاش tsaʿṭāš"
        100: "مية",           # N "mya مية"
        200: "ميتين",         # N "mītīn ميتين"
        300: "ثلاثة مية",     # N "ŧlāŧamya ثلاثة مية"
        400: "أربعة مية",     # N, the example 123456789, "وأربعة مية" "arbɛa mya"
        700: "سبعة مية",      # N, the example 123456789, "وسبعة ميه" "sabɛa mya"
        900: "تسعة مية",      # N, the example 1956, "الف وتسعة مية وستّة وخمسين" "alf w tisɛamya w sitta w xamsīn"
    },
    # Algerian Arabic. Source: Belkassem Ben Sedira, Dictionnaire français-arabe (dialecte d'Algérie), Algiers,
    # 1882, "Notions élémentaires de grammaire arabe", Nombres, pp. XLIII-XLV, read on the page images of the
    # archive.org scan (item dictionnaire-francais-arabe-dialecte-d-al, PDF pages 55-57). The book prints each
    # number in Arabic script beside its French transliteration; each form below is the printed Arabic, without
    # vowel marks, and the comment gives the transliteration. 300 and 400 are printed as two words and written
    # as one, as in the other tables. Only the numbers whose printed word differs from
    # the literary one have a row. 500-900 and 3000 have none: the page gives no 500-900, and its Arabic for
    # 3000 ("ثلثة الاف", transliterated "thelth alaf") writes a ة where the transliteration has none.
    "arq": {
        11: "احداش",          # Ben Sedira 1882 p. XLIV h'adâch
        12: "اثناش",          # Ben Sedira 1882 p. XLIV thnâch
        13: "ثلثاش",          # Ben Sedira 1882 p. XLIV thelethâch
        14: "اربعتاش",        # Ben Sedira 1882 p. XLIV arbâtâch
        15: "خمستاش",         # Ben Sedira 1882 p. XLIV khamstâch
        16: "ستاش",           # Ben Sedira 1882 p. XLIV settâch
        17: "سبعتاش",         # Ben Sedira 1882 p. XLIV sebâtâch
        18: "ثمنتاش",         # Ben Sedira 1882 p. XLIV thementâch
        19: "تسعتاش",         # Ben Sedira 1882 p. XLIV tsâtâch
        100: "مية",           # Ben Sedira 1882 p. XLV mia
        200: "ميتين",         # Ben Sedira 1882 p. XLV mitein
        300: "ثلثمية",        # Ben Sedira 1882 p. XLV thelth mia, printed as two words
        400: "اربعمية",       # Ben Sedira 1882 p. XLV arbâ mia, printed as two words
    },
}


@lru_cache(maxsize=4096)
def resolve_ar_lect(lang: str):
    """The ISO 639-3 code of the lect whose cardinals lang names, or None.

    Only a lect this module ships a table for resolves; every other Arabic code,
    including the macrolanguage ar and the literary arb, returns None and
    keeps the literary cardinals.
    """
    return closest_lang(lang.strip(), AR_LECT_FORMS)


def _lect_cardinal(words: str, number, case: str, lect: str,
                   feminine: bool = False) -> str:
    """Rewrite the literary words of words into lect's.

    The substitution is keyed by VALUE and never by a spelling: the literary word
    for each value in the table is asked of this module, in the case being spoken,
    so a table cannot be thrown off by a change to how the literary form is
    written. Whole words only, and an attached conjunction is kept.

    The tables cite masculine forms only. With ``feminine`` the words for 1 to
    19, which have a gender, stay literary; the tens and hundreds, which have
    one form for both genders, are still rewritten.
    """
    forms = AR_LECT_FORMS.get(lect)
    if not forms:
        return words
    if feminine:
        forms = {value: form for value, form in forms.items() if value >= 20}
    if isinstance(number, int) and number in forms:
        return forms[number]
    said = {}
    for value, form in forms.items():
        literary = _cardinal_ar(value, case)
        if literary and literary != form:
            said[literary] = form
    if not said:
        return words
    pattern = re.compile(r"(?<!\S)(و?)(" + "|".join(re.escape(w) for w in
                                                   sorted(said, key=len, reverse=True)) + r")(?!\S)")
    return pattern.sub(lambda m: m.group(1) + said[m.group(2)], words)


def pronounce_number_ar(number, places=2, scientific=False, ordinals=False,
                        case="nominative", lect=None, gender="masculine"):
    """
    Convert a number to its spoken Arabic equivalent.

    The decimal part is read digit by digit in the masculine citation form
    after "فاصلة" (e.g. 5.2 -> "خمسة فاصلة اثنان").

    Args:
        number (float or int): the number to pronounce
        places (int): maximum decimal places to speak
        scientific (bool): pronounce in scientific notation, in the
            masculine citation forms
        ordinals (bool): pronounce in ordinal form "الأول" instead of "واحد"
        case (str): "nominative" (default, citation forms: خمسون, اثنان,
            مئتان, ...) or "oblique", the case Arabic numerals take in
            connected speech (خمسين, اثنين, مئتين, ...); "genitive" and
            "accusative" are names for the oblique. Only affects the closed
            sets documented on ``_oblique``; every other word is identical
            in both registers. Any other value raises ValueError.
        lect (str, optional): the ISO 639-3 code of an Arabic lect whose own
            cardinal words should be spoken instead of the literary ones --
            ``acw`` (Hijazi), ``afb`` (Gulf), ``arz`` (Egyptian), ``ars``
            (Najdi), ``apc`` (Levantine), ``ary`` (Moroccan), ``aeb`` (Tunisian), ``arq`` (Algerian). The number is
            composed the same way either way and only the words differ; see
            :data:`AR_LECT_FORMS`. A lect with no table, the macrolanguage
            ``ar`` and the literary ``arb`` all keep the literary words.
            Ordinals and scientific notation are unaffected.
        gender (GrammaticalGender or str): the gender of the counted noun,
            "masculine" (default) or "feminine"; any other value raises
            ValueError. See ``_ONES_FEM_AR`` and ``pronounce_ordinal_ar``.
    Returns:
        (str): The pronounced number
    """
    case = _resolve_case_ar(case)
    feminine = _is_feminine_ar(gender)
    if number == float("inf"):
        return _INFINITY_AR
    if number == float("-inf"):
        return _MINUS_AR + " " + _INFINITY_AR
    if scientific:
        if number == 0:
            return _ONES_AR[0]
        n, power = scientific_parts(number, places)
        if power != 0:
            mantissa = pronounce_number_ar(abs(n), places, case=case)
            exponent = pronounce_number_ar(abs(power), places, case=case)
            return "{}{} في عشرة أس {}{}".format(
                _MINUS_AR + " " if n < 0 else "", mantissa,
                _MINUS_AR + " " if power < 0 else "", exponent)
    if ordinals:
        return pronounce_ordinal_ar(number, gender=gender, case=case)
    if number < 0:
        return _MINUS_AR + " " + pronounce_number_ar(abs(number), places,
                                                      case=case, lect=lect,
                                                      gender=gender)

    whole = int(number)
    result = _cardinal_ar(whole, case, feminine, construct=not lect)
    if lect:
        result = _lect_cardinal(result, whole if number == whole else None,
                                case, lect, feminine)
    if isinstance(number, float) and number != whole and places > 0:
        digits = ("%." + str(places) + "f") % (number - whole)
        digits = digits.split(".")[1].rstrip("0")
        if digits:
            result += " " + _DECIMAL_AR + " " + \
                " ".join(_ONES_AR[int(d)] for d in digits)
    return result


def pronounce_ordinal_ar(number, gender="masculine", case="nominative"):
    """
    Pronounce a number as a Modern Standard Arabic ordinal with the definite
    article, e.g. 1 -> "الأول", 25 -> "الخامس والعشرون"; with a feminine
    noun "الأولى", "الخامسة والعشرون".

    The ordinal agrees with its noun in gender (see
    ``_ORDINAL_STEMS_FEM_AR``). Case is visible in writing only in the tens
    of 20th to 99th, which decline like the cardinal tens: الحادي والعشرين.
    Ryding ch. 15 section 2.4: "Both parts of the tens ordinal agree in case
    and definiteness with the modified noun", with "fii l-qarn-i l-Haadii
    wa-l-cishriina" (in the twenty-first century). Arabic Wikipedia
    "العدد والمعدود": "قرأتُ المقالةَ الحاديةَ والعشرين". The teens are
    invariable: Ryding ch. 15 section 2.3, "both parts of the compound teens
    ordinal are always in the accusative case"; the feminine teens take
    عشرة, "al-Haadiyat-a cashrat-a", "al-thaaniyat-a cashrat-a".

    Above 99 the masculine nominative is the definite cardinal ("المئة",
    "الألف"). The hundredth and the thousandth have one form for both
    genders and cases (Ryding ch. 15 section 2.5: "hundredth ... agrees in
    definiteness and case, but not in gender"; Arabic Wikipedia, rule 3 of
    الصياغة على وزن فاعل, quoted at ``_ORDINAL_STEMS_FEM_AR``). No source
    read gives the feminine or oblique of any other ordinal above 99, so
    those raise NotImplementedError rather than return an unattested form.

    Args:
        number (int): the number to pronounce
        gender (GrammaticalGender or str): "masculine" (default) or
            "feminine"
        case (str): None, "nominative" (default), "oblique", "genitive" or
            "accusative"; see ``pronounce_number_ar``
    Returns:
        (str): the ordinal in Arabic
    """
    case = _resolve_case_ar(case)
    feminine = _is_feminine_ar(gender)
    number = int(number)
    if number <= 0:
        raise ValueError("Arabic ordinals start at 1")
    stems = _ORDINAL_STEMS_FEM_AR if feminine else _ORDINAL_STEMS_AR
    units = _ORDINAL_COMPOUND_UNIT_FEM_AR if feminine \
        else _ORDINAL_COMPOUND_UNIT_AR
    if number <= 10:
        return "ال" + stems[number]
    if number < 20:
        return "ال" + units[number - 10] + (" عشرة" if feminine else " عشر")
    if number < 100:
        tens, unit = divmod(number, 10)
        tens_word = _TENS_AR[tens * 10]
        if case == "oblique":
            tens_word = _oblique(tens_word)
        tens_word = "ال" + tens_word
        if unit == 0:
            return tens_word
        return "ال" + units[unit] + " و" + tens_word
    if (feminine or case == "oblique") and number not in (100, 1000):
        raise NotImplementedError(
            "the feminine and oblique Arabic ordinals above 99 are "
            "implemented for 100 and 1000 only")
    # beyond 99 Arabic uses the definite cardinal ("المئة", "الألف")
    return "ال" + _cardinal_ar(number, construct=False)


def nice_number_ar(number, speech=True, denominators=range(1, 11),
                   case="nominative"):
    """Arabic helper for nice_number

    Formats a float as a whole number plus an Arabic fraction noun, e.g.
    4.5 becomes "4 ونصف" for speech and "4 1/2" for text. Fraction nouns
    exist for denominators 2-10 (نصف, ثلث, ربع, ...); the dual is used for
    a numerator of 2 (ثلثان, or ثلثين in the oblique case) and the plural
    for 3-10 (ثلاثة أرباع).

    Args:
        number (int or float): the float to format
        speech (bool): format for speech (True) or display (False)
        denominators (iter of ints): denominators to use, default [1 .. 10]
        case (str): "nominative" (default, e.g. نصفان) or "oblique"
            (نصفين); "genitive" and "accusative" name the oblique, and any
            other value raises ValueError, see ``pronounce_number_ar``.
    Returns:
        (str): The formatted string.
    """
    case = _resolve_case_ar(case)
    result = convert_to_mixed_fraction(number, denominators)
    if not result:
        return str(round(number, 3))
    whole, num, den = result
    if not speech:
        if num == 0:
            return str(whole)
        return '{} {}/{}'.format(whole, num, den)
    if num == 0:
        return str(whole)
    if den in _FRACTIONS_AR:
        singular, dual, plural = _FRACTIONS_AR[den]
        if num == 1:
            frac = singular
        elif num == 2:
            frac = _oblique(dual) if case == "oblique" else dual
        else:
            frac = '{} {}'.format(num, plural)
    elif num == 1:
        frac = 'جزء من {}'.format(_cardinal_ar(den, case))
    else:
        frac = '{} أجزاء من {}'.format(num, _cardinal_ar(den, case))
    if whole == 0:
        return frac
    return '{} و{}'.format(whole, frac)


# ---------------------------------------------------------------------------
# extraction
# ---------------------------------------------------------------------------


def _norm_map(mapping):
    return {_normalize_ar(k): v for k, v in mapping.items()}


_ORDINAL_UNITS_LOOKUP = _norm_map(
    {stem: value for value, stem in _ORDINAL_STEMS_AR.items()})
_ORDINAL_UNITS_LOOKUP.update(_norm_map(
    {stem: value for value, stem in _ORDINAL_STEMS_FEM_AR.items()}))
_ORDINAL_UNITS_LOOKUP.update(_norm_map({"حادي": 1, "حادية": 1}))


