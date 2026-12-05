# Use the library

<!-- agent-hint
covers: four common uses of ovos-number-parser (speech recognition output, speech synthesis input, number extraction, skills) with runnable examples
source: ovos_number_parser/__init__.py, examples/asr_itn.py, examples/tts_normalization.py, examples/ner.py, examples/multilingual.py
generated: no
verify: sed '/^\x60\x60\x60/d' docs/uses.md | .venv/bin/python -I -m doctest -o ELLIPSIS -o NORMALIZE_WHITESPACE /dev/stdin
see: api.md, languages.md, ../README.md
-->

This page shows four uses of the library, each with real output. Each use has a
runnable script in [`examples/`](../examples/).

## Rewrite speech recognition output

Speech to text writes numbers as words, and most downstream systems want
digits ([`examples/asr_itn.py`](../examples/asr_itn.py)). `numbers_to_digits`
rewrites each number in a sentence. `extract_number` returns the value alone.

```python
>>> from ovos_number_parser import numbers_to_digits, extract_number
>>> numbers_to_digits("i need twenty three of them", "en")
'i need 23 of them'
>>> extract_number("three point five liters", "en")
3.5

```

## Prepare text for speech synthesis

Write numbers as words before synthesis, so the voice says "one thousand" and
not "one two three four dot five six"
([`examples/tts_normalization.py`](../examples/tts_normalization.py)).

```python
>>> from ovos_number_parser import pronounce_number, pronounce_ordinal
>>> pronounce_number(1234.56, "en", places=2)
'one thousand, two hundred and thirty four point five six'
>>> pronounce_number(-3.5, "en")
'minus three point five'
>>> pronounce_ordinal(21, "en")
'twenty-first'

```

Pass `gender` for a numeral whose form changes with grammatical gender. The
[API reference](api.md) lists the languages that use it and their default.

```python
>>> from ovos_number_parser import pronounce_number
>>> from ovos_number_parser.util import GrammaticalGender
>>> pronounce_number(2, "pt"), pronounce_number(2, "pt", gender=GrammaticalGender.FEMININE)
('dois', 'duas')

```

## Find numbers in text

Pull cardinal, ordinal and fractional mentions out of free text without a
trained model ([`examples/ner.py`](../examples/ner.py)).

```python
>>> from ovos_number_parser import extract_number, is_fractional, is_ordinal
>>> extract_number("shipped in three boxes", "en")
3
>>> is_ordinal("second", "en"), is_fractional("a quarter", "en")
(2, 0.25)

```

With `ordinals=True`, a line that holds several numbers answers with the number
written first. That number can be an ordinal or a cardinal.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("zwei von dem dritten", "de", ordinals=True)
2

```

## Read and speak many languages

The same calls serve every language. Pass the language code, or a tag with a
region such as `pt-BR`.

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

[`examples/multilingual.py`](../examples/multilingual.py) runs a longer tour.
[Language notes](languages.md) lists the languages and their rules.

## Use it in an OVOS skill

The API is the same in a skill and in a standalone program. Only the source of
the language code differs. A standalone program passes the code itself. A skill
passes the session language.

```python
from ovos_number_parser import extract_number

class MySkill(OVOSSkill):
    def handle_intent(self, message):
        n = extract_number(message.data["utterance"], self.lang)
```

---
[Home](index.md) · [API reference →](api.md)
