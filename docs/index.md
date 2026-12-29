# Documentation
<!-- agent-hint
covers: the reading order of the pages under docs/ and what each page gives the reader
source: ovos_number_parser/__init__.py, ovos_number_parser/numtag_readers.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, migration.md, uses.md, api.md, languages.md, adding-a-language.md
-->

The package is deprecated. [Move to numtag](migration.md) gives the replacement
of each function.

`ovos-number-parser` reads the numbers in a text and speaks numbers as words.

It reads 56 languages. The [support table](languages.md#support-table) lists
each one.

## Quickstart

Install the package as the [README](../README.md#install) tells you. Then call
a reader and a writer.

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> extract_number("dos mil veintitrés", "es")
2023
>>> pronounce_number(3.5, "en")
'three point five'

```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Move to numtag](migration.md) | The numtag call that replaces each public function, and what differs |
| [Use the library](uses.md) | Five tasks with examples: speech recognition output, speech synthesis input, number extraction, many languages and skills |
| [API reference](api.md) | Each public function with its arguments, defaults and errors |
| [Language notes](languages.md) | The support table, the rules of single languages and the known limits |
| [Adding a language](adding-a-language.md) | The steps to add reading and speaking for another language |

Runnable scripts are in [`examples/`](../examples/). The harnesses that compare
the writers with ICU and num2words are in
[`benchmarks/`](../benchmarks/README.md). The rules for agents that change this
repository are in [AGENTS.md](../AGENTS.md).
