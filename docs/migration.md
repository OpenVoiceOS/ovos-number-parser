# Move to numtag
<!-- agent-hint
covers: the numtag call that replaces each public function of ovos_number_parser, what differs, and the functions with no replacement
source: ovos_number_parser/__init__.py, ovos_number_parser/numtag_readers.py
generated: no
verify: python -m pytest tests/test_docs_doctests.py
see: api.md, ../README.md
-->

This page gives the [numtag](https://github.com/TigreGotico/numtag) call for
each public function of this package. The package is deprecated: it gets no new
languages and no fixes.

```bash
uv pip install --prerelease=allow "numtag>=5.8.0a1"
```

The examples on this page run with numtag 5.8.0a1 and later.

## Each function and its replacement

| This package | numtag |
| :--- | :--- |
| `extract_number(text, lang)` | [the first mention of `tag_numbers`](#read-the-first-number) |
| `extract_number_spans(text, lang)`, `NumberSpan` | [`tag_numbers(text, lang)`](#read-each-number-with-its-position), `NumberMention` |
| `is_fractional(text, lang)` | [a mention of the kind `FRACTION`](#test-for-a-fraction-or-an-ordinal) that covers the text |
| `is_ordinal(text, lang)` | [a mention of the kind `ORDINAL`](#test-for-a-fraction-or-an-ordinal) that covers the text |
| `numbers_to_digits(text, lang)` | [`numbers_to_digits(text, lang)`](#write-the-numbers-of-a-text-in-digits) |
| `pronounce_number(number, lang)` | [`spell(number, lang, first=True)[0].text`](#speak-a-number) |
| `pronounce_ordinal(number, lang)` | [`spell(number, lang, form="ordinal", first=True)[0].text`](#speak-an-ordinal-or-a-fraction) |
| `pronounce_fraction("3/4", lang)` | [`spell("3/4", lang, first=True)[0].text`](#speak-an-ordinal-or-a-fraction) |
| `Scale` | `numtag.Scale`, or `"short"` and `"long"` |
| `GrammaticalGender` | the strings `"masculine"`, `"feminine"` and `"neuter"` |
| `DigitPronunciation` | the strings `"digits"` and `"number"` of the argument `decimals` |

## Read the first number

`tag_numbers` returns each number of the text. `extract_number` skips an ordinal
unless `ordinals=True`, so the replacement skips it too.

```python
>>> from numtag import Kind, tag_numbers
>>> def first_number(text, lang):
...     return next((m.number for m in tag_numbers(text, lang) if m.kind is not Kind.ORDINAL), None)
>>> first_number("set a timer for twenty one minutes", "en")
21
>>> first_number("the third of five", "en")
5
>>> first_number("hello world", "en") is None
True

```

- With no number, the answer is `None`. `extract_number` gives `False`.
- `m.number` is an `int` or a `float`. `m.value` is the exact value as a string
  of digits.
- `m.confidence` is below 1 for a word that is often no number, such as an
  article. A caller can skip these.
- To read Arabic-Indic digits in every language, pass `native_digits=True`. This
  package always reads them.
- `scale="short"` or `scale="long"` replaces `short_scale` and `scale`.
- In Luxembourgish, this package also reads a text as German. With numtag, call
  `tag_numbers(text, "de")` for a German text.

## Read each number with its position

```python
>>> [(m.char_span, m.text, m.number) for m in tag_numbers("I have two cats and 3 dogs", "en")]
[((7, 10), 'two', 2), ((20, 21), '3', 3)]

```

`m.char_span` is `(start, end)` and `m.text` is the `surface` of a `NumberSpan`.
The list also holds ordinals. Test `m.kind` to leave them out.

## Test for a fraction or an ordinal

```python
>>> def whole_text(text, lang, kind):
...     found = tag_numbers(text, lang)
...     if len(found) == 1 and found[0].kind is kind and found[0].char_span == (0, len(text)):
...         return found[0].number
>>> whole_text("two thirds", "en", Kind.FRACTION)
0.6666666666666666
>>> whole_text("twenty-first", "en", Kind.ORDINAL)
21
>>> whole_text("three", "en", Kind.ORDINAL) is None
True

```

numtag writes some languages that it does not read. There, compare the text with
the ordinals that `spell` writes:

```python
>>> from numtag import capabilities, spell
>>> capabilities("af")["reader"]
False
>>> ordinals = {spell(n, "af", form="ordinal", first=True)[0].text: n for n in range(1, 101)}
>>> ordinals.get("vyfde")
5

```

## Write the numbers of a text in digits

```python
>>> from numtag import numbers_to_digits
>>> numbers_to_digits("set a timer for five minutes", "en")
'set a timer for 5 minutes'
>>> numbers_to_digits("the third of five", "en", ordinals=True)
'the 3 of 5'

```

Spanish and some more languages keep the word of a half hour: "cinco y media" is
"5 y media", and this package gives "5.5".

For a language that it does not read, numtag raises `UnsupportedLanguageError`.
This package returns the text unchanged.

## Speak a number

`spell` returns each accepted spelling, the best one first. With `first=True` it
writes only that one.

```python
>>> spell(2023, "en", first=True)[0].text
'two thousand and twenty-three'
>>> spell(3.14159, "en", first=True)[0].text
'three point one four two'
>>> spell(2, "pt", gender="feminine", first=True)[0].text
'duas'

```

| Argument of `pronounce_number` | Argument of `spell` |
| :--- | :--- |
| `places`, 3 by default | `places`, 3 by default |
| `scale`, `short_scale` | `scale` |
| `scientific=True` | `scientific=True` |
| `ordinals=True` | `form="ordinal"` |
| `digits=DigitPronunciation.DIGIT_BY_DIGIT` | `decimals="digits"` |
| `digits=DigitPronunciation.FULL_NUMBER` | `decimals="number"` |
| `gender=GrammaticalGender.NEUTRAL` | `gender="neuter"` |
| `case` | `case` |

In some languages the first spelling of numtag is not the form of this package.
numtag has these forms:

- `an`, `ar`, `be`, `bs`, `cy`, `ga`, `is`, `kab`, `mk`, `mwl`, `nl`, `sl`, `sq`,
  `ta` and `zh` have other words or another spelling for some numbers. For 100,
  Macedonian gives "сто" and this package gives "еднасто".
- `km`, `lo`, `my` and `th` have spaces between the parts of a decimal number.
- `gl`, `sl` and `uk` read decimals as a fraction of a power of ten. With
  `decimals="digits"`, they use the decimal word.
- `bg`, `hr` and `sk` read the decimals as one number, and `ro` reads them digit by
  digit. The argument `decimals` selects the other reading.

## Speak an ordinal or a fraction

```python
>>> spell(21, "en", form="ordinal", first=True)[0].text
'twenty-first'
>>> spell("3/4", "en", first=True)[0].text
'three quarters'

```

## Errors

This package answers with another form when a language lacks one. numtag raises
an error, and the caller decides. Each error of numtag is a `ValueError`.

| Case | This package | numtag |
| :--- | :--- | :--- |
| No reader for the language | `NotImplementedError` | `UnsupportedLanguageError` |
| No writer for the language | words of unicode-rbnf, or `NotImplementedError` | `UnsupportedLanguageError` or `NoWriterError` |
| The language has no such form | another form, or `NotImplementedError` | `UnsupportedFormError` |
| The number is above the largest value | scientific form, digits or `NotImplementedError` | `OutOfRangeError` |
| Infinity | a word | `InvalidNumberError` |
| Not a number (NaN) | `ValueError` | `InvalidNumberError` |

A caller that speaks to a person can fall back to digits:

```python
>>> def say(number, lang):
...     try:
...         return spell(number, lang, first=True)[0].text
...     except ValueError:
...         return str(number)
>>> say(7, "en"), say(7, "tlh")
('seven', '7')

```

## No replacement

numtag has no replacement for these calls:

- Speech in `ak`, `ccp`, `chr`, `ee`, `ff`, `fo`, `kl`, `ky`, `lrc`, `qu`, `se`,
  `su`, `vec`, `yue` and `zu`. In these languages this package only calls
  [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf), which has the rules of
  Unicode CLDR. Call that library directly.
- `is_ordinal` in `ak`, `ccp`, `ee`, `ff`, `ky`, `qu`, `su`, `vec` and `yue`.
- A complex number in `pronounce_number`. Speak its two parts with two calls.
- Ordinals in `an`, ordinals above the tenth in `mwl`, and the second in `he`
  without `gender="feminine"`.
- Decimals in `ja`, `kk` and `zh`.
- `pronounce_fraction` for a fraction such as 3/4 in `af`, `am`, `an`, `be`,
  `eo`, `fil`, `kk`, `km`, `ko`, `lo`, `lt`, `lv`, `my`, `sr`, `sw`, `ta`, `th`
  and `vi`. In `ko`, `lt`, `lv`, `sw` and `vi` this package speaks the decimal
  number. `spell(0.75, lang)` gives the same words.

The functions of `ovos_number_parser` that call unicode-rbnf make this call:

```python
>>> from unicode_rbnf import RbnfEngine
>>> RbnfEngine.for_language("zu").format_number(5).text
'kuhlanu'

```
