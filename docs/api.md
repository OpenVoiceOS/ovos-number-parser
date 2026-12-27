# API reference
<!-- agent-hint
covers: each public function of ovos_number_parser with its arguments, defaults, errors and engine
source: ovos_number_parser/__init__.py, ovos_number_parser/numtag_readers.py, ovos_number_parser/numtag_writers.py, ovos_number_parser/util.py
generated: no
verify: python3 docs/check_examples.py
see: languages.md, adding-a-language.md, ../README.md
-->

This page gives the exact call for each public function. Read it when you read
a number from text or speak one.

The functions are in the `ovos_number_parser` package. Each one takes a
language tag, `lang`. [linguatag](https://github.com/TigreGotico/linguatag)
reads the tag. [Language notes](languages.md#how-a-tag-selects-a-language)
tells how a tag selects a language.

## Engines

[numtag](https://github.com/TigreGotico/numtag) reads numbers. The five reading
functions use it for the codes in `NUMTAG_LANGS`, in
`ovos_number_parser/numtag_readers.py`.

`pronounce_number` and `pronounce_ordinal` select an engine by language. See
[`pronounce_fraction`](#pronounce_fractionfraction_word-lang-scalenone) for
fractions.

| Language | Speaks numbers and ordinals |
| :--- | :--- |
| `an`, `mwl` | The shared Romance engine in `util.py` |
| Arabic varieties | `numbers_ar.py` |
| `kab` | `numbers_kab.py` |
| `nl` | `numbers_nl.py` |
| The codes in `NUMTAG_WRITERS` | numtag, and [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf) for some values that numtag refuses |
| Each other language | unicode-rbnf |

```python
>>> from ovos_number_parser import pronounce_number, pronounce_ordinal, is_fractional
>>> pronounce_number(5, "af")
'vyf'

>>> pronounce_ordinal(5, "af")
'vyfde'

>>> is_fractional("half", "af")
Traceback (most recent call last):
    ...
NotImplementedError: Unsupported language: 'af'

```

## Language support of the reading functions

| Function | A language outside `NUMTAG_LANGS` |
| :--- | :--- |
| `extract_number`, `extract_number_spans`, `is_fractional` | raises `NotImplementedError` |
| `numbers_to_digits` | returns the text unchanged |
| `is_ordinal` | looks the text up in the `pronounce_ordinal` forms of the language, and returns `False` when it is not there |

The `is_ordinal` lookup holds the ordinals of 1 to 100, of the hundreds from
200 to 1000, and of 1000000.

The readers return `False`, not `None`, when the text holds no number. Test the
result with `is not False`, because `0` and `0.0` are valid numbers.

## `extract_number(text, lang, short_scale=None, ordinals=False, scale=None)`

Return the first number in the text as an `int` or a `float`, or `False`.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("set a timer for twenty one minutes", "en")
21
>>> extract_number("dos mil veintitrés", "es")
2023
>>> extract_number("einundzwanzig Katzen", "de")
21

```

- `ordinals=True` also reads ordinals. Without it, the function skips them.
- `scale` is a `Scale` value. `None` keeps the scale that numtag has for the
  language.
- `short_scale` is deprecated. Use `scale`.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("un billón", "es")
1000000000000
>>> extract_number("un billón", "es", short_scale=True)
1000000000

```

## `extract_number_spans(text, lang, short_scale=None, ordinals=False, scale=None)`

Return each number in the text, in the order of the text, as a list of
`NumberSpan(start, end, surface, value)`. `start` and `end` are code point
offsets, so `text[start:end] == surface`. The list is empty when the text holds
no number.

```python
>>> from ovos_number_parser import extract_number_spans
>>> extract_number_spans("I have two cats and 3 dogs", "en")
[NumberSpan(start=7, end=10, surface='two', value=2), NumberSpan(start=20, end=21, surface='3', value=3)]
>>> extract_number_spans("nothing", "en")
[]

```

## `is_fractional(input_str, lang, short_scale=None, scale=None)`

Return the value of the text when the whole text is one fraction, or `False`.
In many languages, a denominator word without a count, such as English
`"quarter"`, is not a fraction. English `"half"` is one, and so is Croatian
`"trećina"` (1/3). Use `extract_number_spans` to find a fraction inside a
sentence.

```python
>>> from ovos_number_parser import is_fractional
>>> is_fractional("half", "en"), is_fractional("two thirds", "en")
(0.5, 0.6666666666666666)
>>> is_fractional("the half", "en"), is_fractional("hello", "en")
(False, False)

```

## `is_ordinal(input_str, lang)`

Return the value of the text when the whole text is one ordinal, or `False`.

```python
>>> from ovos_number_parser import is_ordinal
>>> is_ordinal("third", "en"), is_ordinal("twenty-first", "en"), is_ordinal("three", "en")
(3, 21, False)

```

## `numbers_to_digits(utterance, lang, scale=None)`

Return the text with each number that is written in words put in digits.

```python
>>> from ovos_number_parser import numbers_to_digits
>>> numbers_to_digits("set a timer for five minutes", "en")
'set a timer for 5 minutes'
>>> numbers_to_digits("zero point zero zero zero zero zero zero one", "en")
'0.0000001'

```

- A number that is written in digits stays as written (`"007"`). Arabic-Indic
  and Persian digits become Western digits.
- A sign word before digits becomes a sign: `"minus 5"` becomes `"-5"`.
- An ordinal in words stays as written.
- A long decimal keeps each digit that numtag gives.
- French `demie` and `demi`, Galician `media` and Mirandese `meia` stay as
  words in a half hour.
- Portuguese keeps the fraction word and writes its count in digits:
  `"dois e meio"` becomes `"2 e meio"`. A phrase whose value is a whole number
  becomes digits only: `"dois milhões e meio"` becomes `"2500000"`.
- A one-letter Hebrew prefix stays in the text, with a hyphen before the digits.
- A clock time with a point before `Uhr` gets a colon in `de` and `lb`: `"um 13.30 Uhr"` becomes
  `"um 13:30 Uhr"`.

```python
>>> from ovos_number_parser import numbers_to_digits
>>> numbers_to_digits("à cinq heures et demie", "fr")
'à 5 heures et demie'
>>> numbers_to_digits("בשלושה ימים", "he")
'ב-3 ימים'

```

`ovos_number_parser.numtag_readers.numbers_to_digits` also takes
`ordinals=True`. It then writes each ordinal in digits.

## Values that the readers return

numtag gives each value as a string of digits. The readers change it to an
`int` or a `float`.

- A value with a fraction is a `float`.
- When a `float` cannot hold the digits after the point, a decimal rounds half
  up to an `int`.
- A mixed number is a `float`: `5 1/2` is 5.5.
- When a `float` can hold the size of a mixed number but not its fraction, the
  value is the whole part.
- An integer with more digits than Python can write as a string is no number.

## `pronounce_number(number, lang, places=3, short_scale=None, scientific=False, ordinals=False, digits=None, gender=None, scale=None, case=None)`

Return the spoken form of a number.

```python
>>> from ovos_number_parser import pronounce_number
>>> pronounce_number(4.5, "en")
'four point five'
>>> pronounce_number(21, "cs")
'dvacet jedna'
>>> pronounce_number(2023, "gl")
'dous mil vinte e tres'
>>> pronounce_number(10**9, "pt-BR"), pronounce_number(10**9, "pt-PT")
('um bilhão', 'mil milhões')

```

- `number`: an `int`, a `float`, a `Decimal`, a `Fraction`, another real number
  or a `complex`.
- `places`: the number of decimals to speak. The function rounds half away from
  zero. When `places` is above 0 and a value other than 0 rounds to zero, the
  function speaks the decimals up to the first digit that is not zero.
- `scale`: a `Scale` value. `None` selects the scale of the language. For a
  language that numtag writes, it is the scale of its lexicon, so the readers
  and the writers agree. The
  [language table of numtag](https://github.com/TigreGotico/numtag/blob/dev/docs/languages/index.md)
  has a "Scale" column.
  `short_scale` is deprecated.
- `scientific`: read a scientific form, in the languages of the table below.
- `ordinals`: speak an ordinal. Dutch ignores this argument. Call
  `pronounce_ordinal` for Dutch.
- `digits`: a `DigitPronunciation` value, for the languages of the table below.
- `gender`: a `GrammaticalGender` value. `None` selects the default of the
  language. numtag, the `an` and `mwl` engine, the Arabic writer, the Kabyle
  writer and unicode-rbnf receive it. Dutch ignores it.
- `case`: Arabic only. The values are `"nominative"`, `"oblique"`,
  `"genitive"` and `"accusative"`. The last two select the oblique form.

A complex number reads in the form `a plus bi`. NaN raises `ValueError`.
Infinity reads as a word.

A number with more than 4300 integer digits reads in scientific form. Kabyle
raises `OverflowError` above 9999. It raises `ValueError` for a negative number
and for a decimal. A language that no engine speaks raises
`NotImplementedError`.

Each writer has a largest value. Above it, a cardinal in a language other than
Kabyle reads in scientific form or as digits, or the function raises
`NotImplementedError`. Asturian, Occitan and West Frisian raise it from 10**18,
Bengali from 10**12 and Marwari from 10**14. Basque and Norwegian Bokmål also
raise it for a value that is too large. See the
[known limits](languages.md#known-limits) for the open issues about large
values.

### Arguments by language

| Behaviour | Languages |
| :--- | :--- |
| Long scale by default. numtag decides for each language that it writes | `an`, `mwl`, `nl` |
| `digits` has an effect, and `None` reads digit by digit | `bg`, `ca`, `es`, `hr`, `id`, `ms`, `sk`, `sl`, `uk` |
| `digits` has an effect, and `None` reads the decimal part as one number | `an`, `gl`, `mwl`, `pt`, `ro` |
| `scientific=True` has a scientific form (also the Arabic varieties) | `cs`, `el`, `en`, `fa`, `hr`, `id`, `it`, `ms`, `pl`, `ru` |
| Default gender is feminine | `he` |
| Default gender is neuter | `el` |
| Own words for infinity; the other languages use English | `de`, `en`, `es`, `fr`, `it`, `pt`, `ru` |
| Own words for a complex number; the other languages use English | `de`, `en`, `ru` |

The default gender of each other language is masculine.

## `pronounce_ordinal(number, lang, short_scale=None, gender=GrammaticalGender.MASCULINE, scale=None, case=None)`

Return the spoken ordinal of a number. `scale` and `case` work as in
`pronounce_number`.

The default `gender` is masculine for each language.
`pronounce_number(..., ordinals=True)` uses the default of the language, so
Hebrew and Greek can give another form.

```python
>>> from ovos_number_parser import pronounce_ordinal
>>> pronounce_ordinal(21, "en"), pronounce_ordinal(70, "fr-BE")
('twenty-first', 'septantième')

>>> pronounce_ordinal(10**18, "az")
Traceback (most recent call last):
    ...
NotImplementedError: 'az' has no spoken ordinal for 1000000000000000000

```

- A large value can have no ordinal. The function then raises
  `NotImplementedError`. Two languages raise `OverflowError` instead: Kabyle
  above 9999, and Aragonese from 10**15.
- Many languages have no ordinal for a negative number or a decimal, and
  `pronounce_ordinal` raises `NotImplementedError`. Where no engine has such an
  ordinal in a language of `NUMTAG_WRITERS`,
  `pronounce_number(..., ordinals=True)` reads a negative whole number as the
  minus word and the ordinal, and a decimal as a cardinal. In Greek,
  `pronounce_ordinal` also reads a negative whole number in this way.
- For `bg`, `id` and `ms`, `pronounce_number(..., ordinals=True)` can return a
  form where `pronounce_ordinal` raises `NotImplementedError`.
- The Dutch writer returns a negative number or a decimal unchanged, not as a
  string
  ([#699](https://github.com/OpenVoiceOS/ovos-number-parser/issues/699)).
- Kabyle and Arabic ordinals start at 1. A lower number raises `ValueError`.
- An Arabic feminine or oblique ordinal above 99 exists only for 100 and 1000.

## `pronounce_fraction(fraction_word, lang, scale=None)`

Speak a fraction string such as `"3/4"`.

```python
>>> from ovos_number_parser import pronounce_fraction
>>> pronounce_fraction("3/4", "pt")
'três quartos'
>>> pronounce_fraction("3/4", "en")
'three quarters'

```

The function tries these engines in order.

1. numtag, for each language where numtag has a fraction form, except `kab`.
2. The `an` and `mwl` engine.
3. A generic reading for the other languages.

The generic reading depends on the language:

- English reads a cardinal numerator and an ordinal denominator, with its own
  words for halves and quarters.
- Bulgarian reads an odd half as the whole part and `и половина`.
- Persian reads a cardinal numerator and an ordinal denominator from a
  denominator of 11.
- In all other cases, a language in `NUMTAG_WRITERS` reads the whole part and up
  to three decimals. A value from 10**18, or a value too small for three
  decimals, raises `NotImplementedError`.
- Arabic and Dutch use the fraction words of `nice_number` for denominators
  from 2 to 20.
- Each other language reads a cardinal numerator and an ordinal denominator.

A zero denominator raises `ZeroDivisionError`. `an` and `mwl` read it in words.

## Functions of one language

The package also gives `pronounce_number_ar`, `pronounce_ordinal_ar`,
`nice_number_ar`, `pronounce_number_kab`, `pronounce_ordinal_kab`,
`pronounce_number_nl`, `pronounce_ordinal_nl`, `nice_number_nl` and
`nice_number_hr`. A `nice_number_<code>` function formats a number as a mixed
fraction with a spoken denominator. `nice_number_nl(5.5)` is
`"5 en één half"`. There is no `nice_number` function for all languages.

## Enums

Import the enums from `ovos_number_parser.util`.

| Enum | Members |
| :--- | :--- |
| `Scale` | `SHORT`, `LONG` |
| `GrammaticalGender` | `MASCULINE`, `FEMININE`, `NEUTRAL` |
| `DigitPronunciation` | `DIGIT_BY_DIGIT`, `FULL_NUMBER` |

---
[← Use the library](uses.md) · [Home](index.md) · [Language notes →](languages.md)
