# OVOS Number Parser
<!-- agent-hint
covers: what ovos-number-parser does, how to install it, a first example with its output, and where the docs are
source: ovos_number_parser/__init__.py (public functions), ovos_number_parser/numtag_readers.py:NUMTAG_LANGS, pyproject.toml
generated: no
verify: diff <(grep -E '^(from |import |print\()' README.md | .venv/bin/python -I -) <(grep -E '^print\(' README.md | sed 's/^print(.*)  *# //')
see: docs/index.md, docs/uses.md, docs/api.md, docs/languages.md, docs/adding-a-language.md, AGENTS.md
-->

`ovos-number-parser` turns spoken numbers into digits and digits into spoken
words. It reads 51 languages and speaks 40 of them with writers of their own.
It needs no voice assistant.

```text
   "two thousand twenty three"  →  2023  →  "two thousand, twenty three"
```

Words to digits (`extract_number`, `numbers_to_digits`) serves speech
recognition output and number extraction. Digits to words (`pronounce_number`,
`pronounce_ordinal`, `pronounce_fraction`) prepares text for speech synthesis.
[numtag](https://github.com/TigreGotico/numtag) reads the words. The writers
live in this package.

## Install

```bash
uv pip install --prerelease=allow ovos-number-parser
```

## Quick start

Each call takes a text or a number and a language code. The comment after
`print` shows the real output.

```python
from ovos_number_parser import pronounce_number, pronounce_ordinal, extract_number, numbers_to_digits, is_fractional, is_ordinal

# digits -> words
print(pronounce_number(3.5, "en"))  # three point five
print(pronounce_number(2023, "en"))  # two thousand, twenty three
print(pronounce_ordinal(21, "en"))  # twenty-first

# words -> digits
print(extract_number("three point five liters", "en"))  # 3.5
print(extract_number("dos mil veintitrés", "es"))  # 2023
print(numbers_to_digits("set a timer for five minutes", "en"))  # set a timer for 5 minutes

# classification helpers
print(is_fractional("half", "en"))  # 0.5
print(is_ordinal("third", "en"))  # 3

# no number in the text -> False
print(extract_number("hello world", "en"))  # False
```

Pass another language code and the same calls work. A code with a region
(`pt-BR`, `pt-PT`) reads the language of the tag, and the region where the
language has regional forms.

## Supported languages

The leader languages come first in the [support table](docs/languages.md#support-table):
pt-PT, pt-BR, es-CO, fr-FR, it-IT, de-DE, nl-NL, da-DK, kab, hi-IN, bn-IN and
mwr. `python docs/support_table.py` prints the full table. Hindi, Bengali and
Marwari read through numtag but have no writer module here, and Bengali and
Marwari cannot speak numbers.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order of every page |
| [Use the library](docs/uses.md) | Speech recognition output, speech synthesis input, number extraction, skills |
| [API reference](docs/api.md) | Every public function and its parameters |
| [Language notes](docs/languages.md) | The support table, the rules of single languages and the known gaps |
| [Adding a language](docs/adding-a-language.md) | The steps for reading and speaking |
| [examples/](examples/) | Runnable scripts |
| [AGENTS.md](AGENTS.md) | The guide for agents that change this repository |

## Related projects

- [ovos-date-parser](https://github.com/OpenVoiceOS/ovos-date-parser): dates and times
- [ovos-lang-parser](https://github.com/OVOSHatchery/ovos-lang-parser): languages
- [ovos-color-parser](https://github.com/OVOSHatchery/ovos-color-parser): colors

## License

Apache License 2.0.
