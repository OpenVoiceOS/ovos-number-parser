# Documentation
<!-- agent-hint
covers: the reading order of every page under docs/ and what each page gives the reader
source: docs/*.md
generated: no
verify: diff <(ls docs/*.md | sed 's#docs/##' | grep -v '^index.md$' | sort) <(grep -o '^| \[[^]]*\]([a-z-]*\.md)' docs/index.md | sed 's/.*(\(.*\))/\1/' | sort) && diff <(sed -n '/^\x60\x60\x60python/,/^\x60\x60\x60$/p' docs/index.md | sed -e 1d -e '$d' | .venv/bin/python -I -) <(sed -n '/^\x60\x60\x60text/,/^\x60\x60\x60$/p' docs/index.md | sed -e 1d -e '$d')
see: ../README.md, uses.md, api.md, languages.md, adding-a-language.md
-->

`ovos-number-parser` reads spoken numbers as digits and speaks digits as
words, for 51 languages.

Read 51 languages, speak 40 with a writer of their own: the
[support table](languages.md#support-table) lists each language.

## Quickstart

```bash
uv pip install --prerelease=allow ovos-number-parser
```

```python
from ovos_number_parser import extract_number, pronounce_number

print(extract_number("dos mil veintitrés", "es"))
print(pronounce_number(3.5, "en"))
```

```text
2023
three point five
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Use the library](uses.md) | Four uses with real output: speech recognition output, speech synthesis input, number extraction and skills |
| [API reference](api.md) | Every public function with its parameters, defaults and an example, the engine that answers it and the deprecated reader names |
| [Language notes](languages.md) | The support table, the languages with no writer module, the rules of single languages and the known gaps |
| [Adding a language](adding-a-language.md) | The steps to add reading and speaking for another language |

Runnable scripts are in [`examples/`](../examples/). The differential
harnesses against ICU and num2words are in
[`benchmarks/`](../benchmarks/README.md). Rules for agents that change this
repository are in [AGENTS.md](../AGENTS.md).
