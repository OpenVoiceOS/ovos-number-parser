# Adding a language
<!-- agent-hint
covers: the steps to add reading (words to digits) and speaking (digits to words) for a language
source: ovos_number_parser/numtag_readers.py, ovos_number_parser/numtag_writers.py, ovos_number_parser/__init__.py, tests/test_numtag_routed_languages.py, tests/test_lang_parity.py, tests/conftest.py
generated: no
verify: python3 docs/check_examples.py
see: languages.md, api.md, https://github.com/TigreGotico/numtag/blob/dev/docs/adding-a-language.md
-->

This page gives the steps to add a language. Reading and speaking are two
separate jobs. In both jobs, the language data goes into
[numtag](https://github.com/TigreGotico/numtag).

## Add reading

Reading is `extract_number`, `extract_number_spans`, `numbers_to_digits`,
`is_fractional` and `is_ordinal`.

1. Add a numtag lexicon for the language, as
   [numtag's guide](https://github.com/TigreGotico/numtag/blob/dev/docs/adding-a-language.md)
   tells you.
2. When numtag has a release with the lexicon, raise the floor of `numtag` in
   `pyproject.toml` to that release.
3. Add the language code to `NUMTAG_LANGS` in
   `ovos_number_parser/numtag_readers.py`.
4. Add the code to the set in `test_the_routed_languages` in
   `tests/test_numtag_routed_languages.py`. Add a case to `CASES` in that file.
   Take its value from hand arithmetic on the words.
5. Add the name of the language to `NAMES` in `docs/support_table.py`.

The call below shows the check for a case.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("hogeita bat", "eu")
21

```

A test row that numtag reads wrong is a strict xfail. Add the row to
`tests/numtag_xfail.json` with the URL of the issue that tracks it.

## Add speaking

Speaking is `pronounce_number`, `pronounce_ordinal` and `pronounce_fraction`.
Aragonese, Arabic, Kabyle, Mirandese and Dutch have a writer in this package.
Each other language that is not in `NUMTAG_WRITERS` speaks numbers and ordinals
with [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf).

1. Add the writer data to the numtag lexicon.
2. Add the code to `NUMTAG_WRITERS` in `ovos_number_parser/numtag_writers.py`.
3. In the same file, check the gender maps. A bare number must take the counting
   form.
4. In `ovos_number_parser/__init__.py`, set the facts of the language: the decimal
   reading (`_DEFAULT_DIGIT_PRONUNCIATION`), the scientific form (`_SCIENTIFIC_MODE`
   and `_SCIENTIFIC_WORDS`) and the default gender (`_DEFAULT_GENDERS`). The
   decimal reading has an effect only when the code is also in the tuple of the
   `digits` argument in `_pronounce_number_dispatch`.
   The number scale comes from the numtag lexicon.
5. Add the code to `LANGS` in `tests/test_lang_parity.py`.
6. Add a test file with spoken forms for a fixed set of values. Take each
   expected form from a grammar or from native usage, never from the output of
   the code under test.

## Check the result

The parity test calls each function that serves all languages, except
`extract_number_spans`, for each language in its `LANGS` list.

```bash
.venv/bin/python -m pytest tests/test_lang_parity.py tests/test_numtag_routed_languages.py
```

Run `python docs/support_table.py`. Replace the table in
[Language notes](languages.md#support-table) with its output. Then run
`python3 docs/check_examples.py`.

---
[← Language notes](languages.md) · [Home](index.md)
