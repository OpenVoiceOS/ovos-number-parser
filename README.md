# OVOS Number Parser
<!-- agent-hint
covers: what ovos-number-parser does, how to install it, one example with its output, and where the docs are
source: ovos_number_parser/__init__.py, ovos_number_parser/numtag_readers.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md, docs/uses.md, docs/api.md, docs/languages.md, docs/adding-a-language.md, AGENTS.md
-->

**This package is deprecated.** Use
[numtag](https://github.com/TigreGotico/numtag) for numbers and
[chronologia](https://github.com/TigreGotico/chronologia) for dates, times and
lengths of time. This package gets no new languages and no fixes.
[Move to numtag](docs/migration.md) gives the replacement of each function.

`ovos-number-parser` reads the numbers in a text and speaks numbers as words.
It reads 56 languages. It needs no voice assistant.

```text
   "two thousand twenty three"  →  2023  →  "two thousand and twenty-three"
```

Words to digits (`extract_number`, `numbers_to_digits`) serves speech
recognition output. Digits to words (`pronounce_number`, `pronounce_ordinal`,
`pronounce_fraction`) prepares text for speech synthesis.

## Install

```bash
uv pip install --prerelease=allow ovos-number-parser
```

The command needs `--prerelease=allow` because this documentation describes a
prerelease. The newest stable release does not use numtag and has no
`extract_number_spans`.

## Quick start

Each call takes a text or a number and a language code. The comment after
`print` shows the output.

```python
from ovos_number_parser import pronounce_number, pronounce_ordinal, extract_number, numbers_to_digits, is_fractional, is_ordinal

# digits -> words
print(pronounce_number(3.5, "en"))  # three point five
print(pronounce_number(2023, "en"))  # two thousand and twenty-three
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

A code with a region, such as `pt-BR` or `pt-PT`, selects the language. It also
selects the regional forms where the writer of the language has them.

## Languages

The library reads and speaks pt-PT, pt-BR, es-CO, fr-FR, it-IT, de-DE, nl-NL,
da-DK, kab, hi-IN, bn-IN and mwr. The
[support table](docs/languages.md#support-table) lists each language and the
engine that speaks it.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Move to numtag](docs/migration.md) | The numtag call that replaces each function |
| [Documentation index](docs/index.md) | The reading order of the pages |
| [Use the library](docs/uses.md) | Speech recognition output, speech synthesis input, number extraction, skills |
| [API reference](docs/api.md) | Each public function, its arguments and its errors |
| [Language notes](docs/languages.md) | The support table, the rules of single languages and the known limits |
| [Adding a language](docs/adding-a-language.md) | The steps for reading and speaking |
| [OVOS technical manual: Number Parser](https://openvoiceos.github.io/beta-technical-manual/number-parser/) | The library in the OVOS stack |
| [examples/](examples/) | Runnable scripts |
| [AGENTS.md](AGENTS.md) | The guide for agents that change this repository |

## Related projects

- [numtag](https://github.com/TigreGotico/numtag): reads and writes numbers
- [chronologia](https://github.com/TigreGotico/chronologia): dates and times. It replaces `ovos-date-parser`
- [ovos-date-parser](https://github.com/OpenVoiceOS/ovos-date-parser): dates and times
- [ovos-lang-parser](https://github.com/OpenVoiceOS/ovos-lang-parser): language names
- [ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser): colors

## License

[Apache License 2.0](LICENSE).
