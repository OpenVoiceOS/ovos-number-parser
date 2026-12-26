# Use the library
<!-- agent-hint
covers: five tasks of ovos-number-parser (speech recognition output, speech synthesis input, number extraction, many languages, skills) with examples
source: ovos_number_parser/__init__.py, ovos_number_parser/numtag_readers.py, examples/
generated: no
verify: python3 docs/check_examples.py
see: api.md, languages.md, ../README.md
-->

This page shows five tasks, each with an example. The scripts in
[`examples/`](../examples/) show more calls.

## Rewrite speech recognition output

Speech to text writes numbers as words, and most programs want digits
([`examples/asr_itn.py`](../examples/asr_itn.py)). `numbers_to_digits` rewrites
each number in a sentence. `extract_number` returns one value.

```python
>>> from ovos_number_parser import numbers_to_digits, extract_number
>>> numbers_to_digits("i need twenty three of them", "en")
'i need 23 of them'
>>> extract_number("three point five liters", "en")
3.5

```

In some languages `numbers_to_digits` changes the half hour of a clock time to
a decimal, or leaves native digits as written. See the
[known limits](languages.md#known-limits).

## Prepare text for speech synthesis

Write numbers as words before synthesis, so that the voice reads a number as
one value ([`examples/tts_normalization.py`](../examples/tts_normalization.py)).

```python
>>> from ovos_number_parser import pronounce_number, pronounce_ordinal
>>> pronounce_number(1234.56, "en", places=2)
'one thousand two hundred and thirty-four point five six'
>>> pronounce_number(-3.5, "en")
'minus three point five'
>>> pronounce_ordinal(21, "en")
'twenty-first'

```

Pass `gender` for a numeral whose form changes with grammatical gender. The
[API reference](api.md#arguments-by-language) gives the default.

```python
>>> from ovos_number_parser import pronounce_number
>>> from ovos_number_parser.util import GrammaticalGender
>>> pronounce_number(2, "pt"), pronounce_number(2, "pt", gender=GrammaticalGender.FEMININE)
('dois', 'duas')

```

## Find numbers in text

Find cardinal, ordinal and fractional numbers in free text without a trained
model ([`examples/ner.py`](../examples/ner.py)).

```python
>>> from ovos_number_parser import extract_number, is_fractional, is_ordinal
>>> extract_number("shipped in three boxes", "en")
3
>>> is_ordinal("second", "en"), is_fractional("a quarter", "en")
(2, 0.25)

```

`extract_number_spans` returns each number with its position in the text.

With `ordinals=True`, `extract_number` returns the number that the text writes
first. That number can be an ordinal or a cardinal.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("zwei von dem dritten", "de", ordinals=True)
2

```

## Read and speak many languages

The same calls serve each language. Pass the language code, or a tag with a
region such as `pt-BR`
([`examples/multilingual.py`](../examples/multilingual.py)).

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> for lang in ("es", "de", "pt-BR", "fr", "ru"):
...     words = pronounce_number(2023, lang)
...     print(lang, words, extract_number(words, lang))
es dos mil veintitrés 2023
de zweitausenddreiundzwanzig 2023
pt-BR dois mil e vinte e três 2023
fr deux mille vingt-trois 2023
ru две тысячи двадцать три 2023

```

## Use it in an OVOS skill

A skill calls the same functions and passes the session language, `self.lang`.

```python
from ovos_number_parser import extract_number
from ovos_workshop.skills import OVOSSkill


class MySkill(OVOSSkill):
    def handle_intent(self, message):
        n = extract_number(message.data["utterance"], self.lang)
```

---
[Home](index.md) · [API reference →](api.md)
