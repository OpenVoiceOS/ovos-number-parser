import math
import re

from ovos_number_parser.util import (convert_to_mixed_fraction, Scale, GrammaticalGender,
                                     NumberVocabulary, RomanceNumberExtractor,
                                     DigitPronunciation)


_NUM_STRING_FR = {
    0: 'zéro',
    1: 'un',
    2: 'deux',
    3: 'trois',
    4: 'quatre',
    5: 'cinq',
    6: 'six',
    7: 'sept',
    8: 'huit',
    9: 'neuf',
    10: 'dix',
    11: 'onze',
    12: 'douze',
    13: 'treize',
    14: 'quatorze',
    15: 'quinze',
    16: 'seize',
    20: 'vingt',
    30: 'trente',
    40: 'quarante',
    50: 'cinquante',
    60: 'soixante',
    70: 'soixante-dix',
    80: 'quatre-vingt',
    90: 'quatre-vingt-dix'
}

_FRACTION_STRING_FR = {
    2: 'demi',
    3: 'tiers',
    4: 'quart',
    5: 'cinquième',
    6: 'sixième',
    7: 'septième',
    8: 'huitième',
    9: 'neuvième',
    10: 'dixième',
    11: 'onzième',
    12: 'douzième',
    13: 'treizième',
    14: 'quatorzième',
    15: 'quinzième',
    16: 'seizième',
    17: 'dix-septième',
    18: 'dix-huitième',
    19: 'dix-neuvième',
    20: 'vingtième'
}


def swap_gender_fr(word, gender):
    """Swap a French number word to the requested grammatical gender.

    Only "un" inflects for gender in the cardinals used here ("un"/"une");
    every other word is returned unchanged.
    """
    if gender == GrammaticalGender.FEMININE and word == "un":
        return "une"
    if gender == GrammaticalGender.MASCULINE and word == "une":
        return "un"
    return word


def pluralize_fr(word):
    """Regular French plural for the scale/hundred words used here."""
    if not word.endswith("s"):
        return word + "s"
    return word


# Number vocabulary driving the shared RomanceNumberExtractor. French is
# vigesimal in the 70s/80s/90s and the standalone twenties/teens are single
# words; the standard-French (France) system used here follows the Académie
# francaise numeral rules and the 1990 rectifications orthographiques
# (Journal officiel de la Republique francaise, 6 dec. 1990) - see the
# extract_number_fr docstring for the full citation. The vigesimal tens and
# the invariable "et"/"tiers"/"demi" quirks are handled by the French hooks
# below rather than by editing the shared engine.
_FR = NumberVocabulary(
    LANG="fr-FR",
    swap_gender=swap_gender_fr,
    pluralize=pluralize_fr,

    HUNDRED_PARTICLE="cent",  # "cent un" - no "un cent"
    DENOMINATOR_PARTICLE="ièmes",
    DIVIDED_BY_ZERO="divisé par zéro",
    NO_PREV_UNIT=[100, 1000],  # "cent"/"mille", never "un cent"/"un mille"
    NO_PLURAL=[1000],  # "mille" is invariable: "deux mille", never "deux milles"

    # French follows the long scale: million 10^6, milliard 10^9, billion 10^12
    DEFAULT_SCALE=Scale.LONG,
    JOIN_WORD=["et"],

    JOINER_ON_TWENTYS=True,   # "vingt et un" (extraction keeps the joiner)
    JOINER_ON_HUNDREDS=False,  # "cent un", never "cent et un"
    JOINER_ON_THOUSANDS=False,
    JOINER_ON_SCALE_REMAINDER=False,

    DECIMAL_MARKER=["virgule"],
    NEGATIVE_SIGN=["moins"],
    UNITS={
        0: 'zéro',
        1: 'un',
        2: 'deux',
        3: 'trois',
        4: 'quatre',
        5: 'cinq',
        6: 'six',
        7: 'sept',
        8: 'huit',
        9: 'neuf'
    },
    TENS={
        10: 'dix',
        11: 'onze',
        12: 'douze',
        13: 'treize',
        14: 'quatorze',
        15: 'quinze',
        16: 'seize',
        20: 'vingt',
        30: 'trente',
        40: 'quarante',
        50: 'cinquante',
        60: 'soixante'
        # 70/80/90 are vigesimal ("soixante-dix", "quatre-vingts",
        # "quatre-vingt-dix"): they are composed by addition after the French
        # vigesimal hook collapses "quatre-vingt(s)" to a single 80 token, and
        # the regional forms (septante/octante/nonante) are ALT_SPELLINGS.
    },
    HUNDREDS={
        100: 'cent'  # 200-900 are "deux cent" .. "neuf cent"
    },
    FRACTION={
        2: 'demi',
        3: 'tiers',
        4: 'quart',
        5: 'cinquième',
        6: 'sixième',
        7: 'septième',
        8: 'huitième',
        9: 'neuvième',
        10: 'dixième',
        11: 'onzième',
        12: 'douzième',
        13: 'treizième',
        14: 'quatorzième',
        15: 'quinzième',
        16: 'seizième',
        17: 'dix-septième',
        18: 'dix-huitième',
        19: 'dix-neuvième',
        20: 'vingtième',
        100: 'centième',
        1000: 'millième'
    },
    SHORT_SCALE={
        10 ** 3: "mille",
        10 ** 6: "million",
        10 ** 9: "milliard",
        10 ** 12: "billion"
    },
    LONG_SCALE={
        10 ** 3: "mille",
        10 ** 6: "million",
        10 ** 9: "milliard",
        10 ** 12: "billion",
        10 ** 18: "trillion"
    },
    GENDERED_SPELLINGS={
        GrammaticalGender.FEMININE: {1: "une"},
    },
    ALT_SPELLINGS={
        "une": 1,
        # Belgian / Swiss regional decades stand as single tens words
        "septante": 70,
        "octante": 80,
        "huitante": 80,
        "nonante": 90,
        # the vigesimal hook collapses "quatre-vingt(s)" to this token
        "quatrevingt": 80,
        "quatrevingts": 80,
        # thousand spelled "mil"/"millier"; accent-free "zero"
        "mil": 1000,
        "millier": 1000,
        "milliers": 1000,
        "zero": 0,
    },
    ORDINAL_UNITS={
        1: 'premier',
        2: 'deuxième',
        3: 'troisième',
        4: 'quatrième',
        5: 'cinquième',
        6: 'sixième',
        7: 'septième',
        8: 'huitième',
        9: 'neuvième'
    },
    ORDINAL_TENS={
        10: 'dixième',
        20: 'vingtième',
        30: 'trentième',
        40: 'quarantième',
        50: 'cinquantième',
        60: 'soixantième',
        70: 'soixante-dixième',
        80: 'quatre-vingtième',
        90: 'quatre-vingt-dixième'
    },
    ORDINAL_HUNDREDS={
        100: 'centième'
    },
    ORDINAL_SHORT_SCALE={
        10 ** 3: "millième",
        10 ** 6: "millionième",
        10 ** 9: "milliardième"
    },
    ORDINAL_LONG_SCALE={
        10 ** 3: "millième",
        10 ** 6: "millionième",
        10 ** 9: "milliardième"
    }
)

class FrenchNumberExtractor(RomanceNumberExtractor):
    """French pronunciation overrides for the shared Romance engine.

    French cannot be produced by the generic addition-based
    ``_pronounce_up_to_999``: 17-19 are compound ("dix-sept"), the "et"
    joiner applies only to X1 in the 20s-60s (never 71's "soixante-et-onze"
    special-case, never 80s/90s), tens/units join with hyphens, 70-99 are
    vigesimal (60+teens, 4x20+teens), and 200-900 multiply the hundred with
    a plural "-s" only on a bare round hundred.

    ``decimal_tens`` holds the regional words that replace a vigesimal ten
    ("septante" for 70); they compound like the tens 20-60.
    """

    def __init__(self, vocab, decimal_tens=None):
        super().__init__(vocab)
        self.decimal_tens = decimal_tens or {}

    def _pronounce_1_99_fr(self, n):
        assert 0 <= n <= 99
        if n <= 16:
            return _NUM_STRING_FR[n]
        if 17 <= n <= 19:
            return "dix-" + _NUM_STRING_FR[n - 10]

        ten, unit = divmod(n, 10)
        tens_word = ten * 10

        if tens_word in self.decimal_tens:
            word = self.decimal_tens[tens_word]
            if unit == 0:
                return word
            if unit == 1:
                return word + "-et-" + _NUM_STRING_FR[1]
            return word + "-" + _NUM_STRING_FR[unit]

        if unit == 0:
            if tens_word == 70:
                return "soixante-dix"
            if tens_word == 80:
                return "quatre-vingts"
            if tens_word == 90:
                return "quatre-vingt-dix"
            return _NUM_STRING_FR[tens_word]

        if tens_word == 70:
            if n == 71:
                return "soixante-et-onze"
            if unit < 7:
                return "soixante-" + _NUM_STRING_FR[10 + unit]
            return "soixante-dix-" + _NUM_STRING_FR[unit]

        if tens_word == 80:
            return "quatre-vingt-" + _NUM_STRING_FR[unit]

        if tens_word == 90:
            if unit < 7:
                return "quatre-vingt-" + _NUM_STRING_FR[10 + unit]
            return "quatre-vingt-dix-" + _NUM_STRING_FR[unit]

        # 20-60
        if unit == 1:
            return _NUM_STRING_FR[tens_word] + "-et-" + _NUM_STRING_FR[1]
        return _NUM_STRING_FR[tens_word] + "-" + _NUM_STRING_FR[unit]

    def _pronounce_up_to_999(self, n, gender=GrammaticalGender.MASCULINE,
                             force_hundreds_join=False, terminal_group=True):
        assert 0 <= n <= 999
        if n < 100:
            return self._pronounce_1_99_fr(n)

        h, rest = divmod(n, 100)
        if h == 1:
            part = "cent"
        else:
            part = _NUM_STRING_FR[h] + " cent"
            # "deux cents" (round) but "deux cent un"; a round hundred is
            # plural even when a scale word ("mille") follows it, so the
            # engine's terminal_group flag (which is False for a hundreds
            # group nested under a higher scale) is deliberately ignored here.
            if rest == 0:
                part += "s"
        if rest:
            part += " " + self._pronounce_1_99_fr(rest)
        return part

    def pronounce_number(self, number, places=2, scale=None, ordinals=False,
                         digits=None,
                         gender=GrammaticalGender.MASCULINE,
                         _force_hundreds_join=False, _under_higher_scale=False,
                         _fraction_digits=False):
        """French-specific top-level quirks that predate the shared engine.

        Kept as an override rather than a change to the shared engine: (1)
        magnitudes from 10 ** 15 up fall back to a raw numeral, which
        ``ovos_number_parser.pronounce_number`` reads scientifically; (2) an
        integer-valued float ("80.0") is normalised to ``int`` first so it
        never enters the decimal branch, avoiding the shared engine's
        "quatre-vingts virgule zéro" artifact for a value with no fractional
        part.
        """
        if digits is None:
            digits = DigitPronunciation.DIGIT_BY_DIGIT
        if ordinals or not isinstance(number, (int, float)) \
                or (isinstance(number, float) and not math.isfinite(number)):
            return super().pronounce_number(number, places, scale, ordinals,
                                            digits, gender,
                                            _force_hundreds_join, _under_higher_scale,
                                            _fraction_digits)

        abs_n = abs(number)
        if abs_n >= 10 ** 15:
            sign = "moins " if number < 0 else ""
            return sign + str(abs_n)

        if isinstance(number, float) and number == int(number):
            number = int(number)

        result = super().pronounce_number(number, places, scale, ordinals,
                                          digits, gender,
                                          _force_hundreds_join,
                                          _under_higher_scale,
                                          _fraction_digits)
        result = _fix_vingt_cent_plural_fr(result)
        # only the final "un" agrees with the noun; a count before "mille" or
        # "million" keeps "un" (ICU RBNF fr spellout-cardinal-feminine)
        if gender == GrammaticalGender.FEMININE and isinstance(number, int):
            result = re.sub(r"\bun$", "une", result)
        return result

    def pronounce_ordinal(self, number, gender=GrammaticalGender.MASCULINE,
                          scale=None):
        """The ordinal is the cardinal with the suffix -ième on its last word.

        TLFi "-ième": "-ième sert à former des adjectifs numéraux ordinaux
        [...] : deuxième, troisième, centième, cent unième, deux cent
        troisième". The final mute e drops ("quatre" -> "quatrième"), "cinq"
        takes a u and "neuf" a v (TLFi "cinquième", "neuvième"), the plural -s
        of "quatre-vingts", "cents" and "millions" drops (TLFi
        "quatre-vingtième", "Qui occupe le rang marqué par le nombre
        quatre-vingts"), and a final "un" gives "unième" (TLFi "unième":
        "vingt et unième, quatre vingt-unième, cent unième"). Rank 1 is
        "premier"/"première", and a round million or milliard takes no "un"
        (TLFi "millionième": "Qui occupe le rang marqué par le nombre d'un
        million")."""
        if not isinstance(number, (int, float)) or int(number) == 0:
            return super().pronounce_ordinal(number, gender, scale)
        if number < 0:
            return f"{self.vocab.NEGATIVE_SIGN[0]} " \
                   f"{self.pronounce_ordinal(abs(number), gender, scale)}"
        if int(number) == 1:
            return "première" if gender == GrammaticalGender.FEMININE \
                else "premier"
        cardinal = self.pronounce_number(int(number), scale=scale)
        if cardinal.startswith("un ") and " " not in cardinal[3:]:
            cardinal = cardinal[3:]
        if cardinal.endswith("s") and not cardinal.endswith("trois"):
            cardinal = cardinal[:-1]
        # "millionième" is a numeral adjective, not the noun "million", so a
        # round "cents" or "quatre-vingts" before it loses its -s as before
        # "mille" (see _VINGT_CENT_BEFORE_MILLE_FR)
        cardinal = _VINGT_CENT_BEFORE_LAST_WORD_FR.sub(r"\1", cardinal)
        if cardinal.endswith("cinq"):
            return cardinal + "uième"
        if cardinal.endswith("neuf"):
            return cardinal[:-1] + "vième"
        if cardinal.endswith("e"):
            cardinal = cardinal[:-1]
        return cardinal + "ième"


#: "quatre-vingts" and "cents" lose their plural -s directly before "mille".
#: Académie française (Dictionnaire, 9e éd., "vingt"/"cent"): vingt and cent
#: "restent invariables s'ils sont suivis d'un autre nombre ou de mille"
#: ("quatre-vingt mille", "trois cent mille"), but they DO agree before
#: millier/million/milliard, "qui sont des noms et non des adjectifs numéraux"
#: ("deux cents millions"), so only " mille" drops the -s. The -s is added
#: unconditionally when the group is a round hundred/eighty, which is correct
#: when the group is terminal or precedes a noun scale; this trims it back for
#: the one case where it is wrong.
_VINGT_CENT_BEFORE_MILLE_FR = re.compile(r"(quatre-vingt|cent)s(?= mille\b)")
_VINGT_CENT_BEFORE_LAST_WORD_FR = re.compile(r"(quatre-vingt|cent)s(?= \S+$)")


def _fix_vingt_cent_plural_fr(text: str) -> str:
    return _VINGT_CENT_BEFORE_MILLE_FR.sub(r"\1", text)


FR = FrenchNumberExtractor(_FR)
#: Belgian and Swiss French read 70 and 90 decimally, Swiss French 80 too
#: (CLDR RBNF fr_BE and fr_CH spellout-cardinal)
FR_BE = FrenchNumberExtractor(_FR, {70: "septante", 90: "nonante"})
FR_CH = FrenchNumberExtractor(_FR, {70: "septante", 80: "huitante",
                                    90: "nonante"})


def pronounce_number_fr(number, places=2):
    """Thin back-compat wrapper over the shared engine.

    The legacy recursive implementation has been replaced by
    :class:`FrenchNumberExtractor`; this wrapper only keeps the historical
    module-level name importable for existing callers.
    """
    return FR.pronounce_number(number, places)


def nice_number_fr(number, speech=True, denominators=range(1, 21)):
    """ French helper for nice_number

    This function formats a float to human understandable functions. Like
    4.5 becomes "4 et demi" for speech and "4 1/2" for text

    Args:
        number (int or float): the float to format
        speech (bool): format for speech (True) or display (False)
        denominators (iter of ints): denominators to use, default [1 .. 20]
    Returns:
        (str): The formatted string.
    """
    strNumber = ""
    whole = 0
    num = 0
    den = 0

    result = convert_to_mixed_fraction(number, denominators)

    if not result:
        # Give up, just represent as a 3 decimal number
        whole = round(number, 3)
    else:
        whole, num, den = result

    if not speech:
        if num == 0:
            strNumber = '{:,}'.format(whole)
            strNumber = strNumber.replace(",", " ")
            strNumber = strNumber.replace(".", ",")
            return strNumber
        else:
            return '{} {}/{}'.format(whole, num, den)
    else:
        if num == 0:
            # if the number is not a fraction, nothing to do
            strNumber = str(whole)
            strNumber = strNumber.replace(".", ",")
            return strNumber
        den_str = _FRACTION_STRING_FR[den]
        # if it is not an integer
        if whole == 0:
            # if there is no whole number
            if num == 1:
                # if numerator is 1, return "un demi", for example
                strNumber = 'un {}'.format(den_str)
            else:
                # else return "quatre tiers", for example
                strNumber = '{} {}'.format(num, den_str)
        elif num == 1:
            # if there is a whole number and numerator is 1
            if den == 2:
                # if denominator is 2, return "1 et demi", for example
                strNumber = '{} et {}'.format(whole, den_str)
            else:
                # else return "1 et 1 tiers", for example
                strNumber = '{} et 1 {}'.format(whole, den_str)
        else:
            # else return "2 et 3 quart", for example
            strNumber = '{} et {} {}'.format(whole, num, den_str)
        if num > 1 and den != 3:
            # if the numerator is greater than 1 and the denominator
            # is not 3 ("tiers"), add an s for plural
            strNumber += 's'

    return strNumber


