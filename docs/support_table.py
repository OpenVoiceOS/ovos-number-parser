"""Print the support table of docs/languages.md, built from the library itself.

Run: python docs/support_table.py
"""
import re
from importlib.util import find_spec

from ovos_number_parser import extract_number, pronounce_fraction, pronounce_number, pronounce_ordinal
from ovos_number_parser.numtag_readers import NUMTAG_LANGS
from ovos_number_parser.numtag_writers import NUMTAG_WRITERS

#: leader languages first, in the order of the docs standard: tag, language code, name
LEADERS = [("pt-PT", "pt", "European Portuguese"), ("pt-BR", "pt", "Brazilian Portuguese"),
           ("es-CO", "es", "Colombian Spanish"), ("fr-FR", "fr", "French"), ("it-IT", "it", "Italian"),
           ("de-DE", "de", "German"), ("nl-NL", "nl", "Dutch"), ("da-DK", "da", "Danish"),
           ("kab", "kab", "Kabyle"), ("hi-IN", "hi", "Hindi"), ("bn-IN", "bn", "Bengali"),
           ("mwr", "mwr", "Marwari")]
NAMES = {
    "an": "Aragonese", "ar": "Arabic", "ast": "Asturian", "az": "Azerbaijani", "bg": "Bulgarian",
    "bn": "Bengali", "ca": "Catalan", "cs": "Czech", "da": "Danish", "de": "German", "el": "Greek",
    "en": "English", "eo": "Esperanto", "es": "Spanish", "et": "Estonian", "eu": "Basque",
    "fa": "Persian", "fi": "Finnish", "fr": "French", "fy": "West Frisian", "gl": "Galician",
    "he": "Hebrew", "hi": "Hindi", "hr": "Croatian", "hu": "Hungarian", "id": "Indonesian",
    "it": "Italian", "ja": "Japanese", "kab": "Kabyle", "ko": "Korean", "lb": "Luxembourgish", "lt": "Lithuanian",
    "lv": "Latvian", "ms": "Malay",
    "mt": "Maltese", "mwl": "Mirandese", "mwr": "Marwari", "nb": "Norwegian Bokmål", "ne": "Nepali",
    "nl": "Dutch", "nn": "Norwegian Nynorsk", "oc": "Occitan", "pl": "Polish", "pt": "Portuguese",
    "ro": "Romanian", "ru": "Russian", "sk": "Slovak", "sl": "Slovenian", "sq": "Albanian",
    "sr": "Serbian", "sv": "Swedish", "sw": "Swahili", "tr": "Turkish", "uk": "Ukrainian", "vi": "Vietnamese",
    "zh": "Chinese"}


def spoken(call):
    """Whether ``call`` answers with words: no exception and no digit in the answer."""
    try:
        return not re.search(r"\d", call())
    except Exception:
        return False


def row(tag, name):
    code = tag.partition("-")[0]
    module = find_spec(f"ovos_number_parser.numbers_{'id' if code == 'ms' else code}") is not None
    cells = [spoken(lambda: pronounce_number(21, tag)), spoken(lambda: pronounce_ordinal(21, tag)),
             spoken(lambda: pronounce_fraction("1/2", tag))]
    writer = ("numtag" if code in NUMTAG_WRITERS else "module" if module
              else "unicode-rbnf" if cells[0] else "none")
    read = extract_number("21", tag) == 21
    return (f"| `{tag}` | {name} | {'yes' if read else 'no'} | {writer} | "
            + " | ".join("yes" if c else "no" for c in cells) + " |")


def table():
    leader_codes = {code for _, code, _ in LEADERS}
    lines = ["| Tag | Language | Reads | Writer | Speaks numbers | Speaks ordinals | Speaks fractions |",
             "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"]
    lines += [row(tag, name) for tag, _, name in LEADERS]
    lines += [row(code, NAMES[code]) for code in sorted(NUMTAG_LANGS - leader_codes)]
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
