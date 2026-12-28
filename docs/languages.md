# Language notes
<!-- agent-hint
covers: the support table, how a tag selects a language, the rules of single languages and the known limits
source: ovos_number_parser/numtag_readers.py, ovos_number_parser/numtag_writers.py, ovos_number_parser/__init__.py, ovos_number_parser/numbers_*.py, tests/test_lang_parity.py, docs/support_table.py
generated: the support table, by docs/support_table.py
verify: python3 docs/check_examples.py
see: api.md, adding-a-language.md, ../README.md
-->

This page lists the languages, gives the rules of single languages and states
the known limits. Read it before you rely on one language.

## Support table

The library reads 56 languages. The codes are in `NUMTAG_LANGS` in
`ovos_number_parser/numtag_readers.py`.

The "Writer" column names the engine that speaks numbers. `module` is a
`numbers_<code>.py` file in this package. `numtag` means that the code is in
`NUMTAG_WRITERS`. A `yes` in a speaking column means that the call returns words
and no digit, for 21, for the ordinal 21 and for the fraction 1/2.

`python docs/support_table.py` prints the table from the installed package.

| Tag | Language | Reads | Writer | Speaks numbers | Speaks ordinals | Speaks fractions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `pt-PT` | European Portuguese | yes | numtag | yes | yes | yes |
| `pt-BR` | Brazilian Portuguese | yes | numtag | yes | yes | yes |
| `es-CO` | Colombian Spanish | yes | numtag | yes | yes | yes |
| `fr-FR` | French | yes | numtag | yes | yes | yes |
| `it-IT` | Italian | yes | numtag | yes | yes | yes |
| `de-DE` | German | yes | numtag | yes | yes | yes |
| `nl-NL` | Dutch | yes | module | yes | yes | yes |
| `da-DK` | Danish | yes | numtag | yes | yes | yes |
| `kab` | Kabyle | yes | module | yes | yes | yes |
| `hi-IN` | Hindi | yes | numtag | yes | yes | yes |
| `bn-IN` | Bengali | yes | numtag | yes | yes | yes |
| `mwr` | Marwari | yes | numtag | yes | yes | yes |
| `an` | Aragonese | yes | module | yes | yes | yes |
| `ar` | Arabic | yes | module | yes | yes | yes |
| `ast` | Asturian | yes | numtag | yes | yes | yes |
| `az` | Azerbaijani | yes | numtag | yes | yes | yes |
| `bg` | Bulgarian | yes | numtag | yes | yes | yes |
| `ca` | Catalan | yes | numtag | yes | yes | yes |
| `cs` | Czech | yes | numtag | yes | yes | yes |
| `el` | Greek | yes | numtag | yes | yes | yes |
| `en` | English | yes | numtag | yes | yes | yes |
| `eo` | Esperanto | yes | unicode-rbnf | yes | yes | yes |
| `et` | Estonian | yes | numtag | yes | yes | yes |
| `eu` | Basque | yes | numtag | yes | yes | yes |
| `fa` | Persian | yes | numtag | yes | yes | yes |
| `fi` | Finnish | yes | numtag | yes | yes | yes |
| `fy` | West Frisian | yes | numtag | yes | yes | yes |
| `gl` | Galician | yes | numtag | yes | yes | yes |
| `he` | Hebrew | yes | numtag | yes | yes | yes |
| `hr` | Croatian | yes | numtag | yes | yes | yes |
| `hu` | Hungarian | yes | numtag | yes | yes | yes |
| `id` | Indonesian | yes | numtag | yes | yes | yes |
| `ja` | Japanese | yes | unicode-rbnf | yes | yes | yes |
| `ko` | Korean | yes | numtag | yes | yes | yes |
| `lb` | Luxembourgish | yes | numtag | yes | yes | yes |
| `lt` | Lithuanian | yes | numtag | yes | no | yes |
| `lv` | Latvian | yes | numtag | yes | no | yes |
| `ms` | Malay | yes | numtag | yes | yes | yes |
| `mt` | Maltese | yes | unicode-rbnf | yes | no | no |
| `mwl` | Mirandese | yes | module | yes | yes | yes |
| `nb` | Norwegian Bokmål | yes | numtag | yes | yes | yes |
| `ne` | Nepali | yes | numtag | yes | yes | yes |
| `nn` | Norwegian Nynorsk | yes | numtag | yes | yes | yes |
| `oc` | Occitan | yes | numtag | yes | yes | yes |
| `pl` | Polish | yes | numtag | yes | yes | yes |
| `ro` | Romanian | yes | numtag | yes | yes | yes |
| `ru` | Russian | yes | numtag | yes | yes | yes |
| `sk` | Slovak | yes | numtag | yes | yes | yes |
| `sl` | Slovenian | yes | numtag | yes | yes | yes |
| `sq` | Albanian | yes | unicode-rbnf | yes | no | no |
| `sr` | Serbian | yes | unicode-rbnf | yes | yes | yes |
| `sv` | Swedish | yes | numtag | yes | yes | yes |
| `sw` | Swahili | yes | numtag | yes | yes | yes |
| `tr` | Turkish | yes | numtag | yes | yes | yes |
| `uk` | Ukrainian | yes | numtag | yes | yes | yes |
| `vi` | Vietnamese | yes | numtag | yes | yes | yes |
| `zh` | Chinese | yes | unicode-rbnf | yes | yes | yes |

`tests/test_lang_parity.py` calls each function that serves all languages,
except `extract_number_spans`, for the 41 languages of the parity test.

The speaking functions also serve a language outside this table when
unicode-rbnf has its rules, such as `th`. `extract_number` does not read it.

```python
>>> from ovos_number_parser import extract_number, numbers_to_digits
>>> extract_number("En la urbo loĝas tridek homoj.", "eo")
30
>>> numbers_to_digits("今年公司卖出二百四十七台电脑。", "zh")
'今年公司卖出247台电脑。'
>>> from ovos_number_parser import pronounce_number, pronounce_ordinal
>>> pronounce_number(21, "eo"), pronounce_ordinal(21, "eo")
('dudek unu', 'dudek unua')
>>> pronounce_number(21, "bn"), pronounce_ordinal(7, "bn")
('একুশ', 'সপ্তম')

```

## How a tag selects a language

[linguatag](https://github.com/TigreGotico/linguatag) reads the tag, in any
letter case, with `-` or `_` between the subtags. The language comes from the
first subtag.

- `no` selects `nb`, `azj` selects `az`, `ekk` selects `et`, `pes` selects `fa`
  and `zsm` selects `ms`.
- `fil` (Filipino) does not select Finnish.
- Each tag for which linguatag's `is_arabic_variety` is true selects Arabic.
- For Portuguese, a tag with the region of Brazil speaks the Brazilian forms. A
  bare `pt` speaks the European forms.
- `fr-BE` and `fr-CH` speak the Belgian and Swiss forms.

```python
>>> from ovos_number_parser import pronounce_number
>>> pronounce_number(16, "pt-PT"), pronounce_number(16, "pt-BR")
('dezasseis', 'dezesseis')

```

## Arabic

`numbers_ar.py` speaks the literary forms. A variety with its own table speaks
its own cardinal words. The tables are for `acw`, `aeb`, `afb`, `apc`, `arq`,
`ars`, `ary` and `arz`. With a feminine `gender`, the words for 1 to 19 stay
literary in each variety.

```python
>>> from ovos_number_parser import pronounce_number
>>> pronounce_number(21, "ary"), pronounce_number(44, "ary")
('واحد وعشرين', 'ربعة وربعين')

```

- The default case is nominative for `ar` and `arb`, and oblique for the other
  varieties. An ordinal is nominative unless you pass `case`.
- `gender` is masculine or feminine. A neutral gender raises `ValueError`.
- A cardinal from 3 to 10 takes the form opposite to the gender of the noun
  (Ryding 2005, ch. 15).

The reading functions pass `ar` to numtag for each variety. They do not use the
numtag lexicon of a single variety, so some colloquial words read no number
([numtag#266](https://github.com/TigreGotico/numtag/issues/266)).

## Dutch

`numbers_nl.py` writes a cardinal as one word up to `duizend`. A space follows
`duizend`, and `miljoen` and `miljard` are separate words (Taaladvies,
"Aaneenschrijven van telwoorden"). The number 1 alone reads `één`. A trema
separates two vowels, as in `tweeëntwintig` (Taaladvies, "Klinkerbotsing").

The writer uses the long scale. It ignores `scale`, `gender`, `ordinals` and
`scientific`. Use `pronounce_ordinal` for an ordinal.

## Luxembourgish

`lb` reads its own words. People in Luxembourg also write German, and "sechs",
"null" and digits are words of both languages. A text reads as German when
German finds more of it and holds each number that Luxembourgish finds. So
"zwei Komma sechs" is 2.6. A text with a number word that only Luxembourgish has
reads as Luxembourgish: "dräi Euro an zwanzig Cent" gives 3, and "zwanzig" gives
no number. The articles `en` and `eng` read as 1, as `ein`
does in German.

```python
>>> from ovos_number_parser import extract_number, pronounce_fraction, pronounce_number
>>> extract_number("Volume op fofzeg", "lb"), extract_number("zwei Komma sechs", "lb")
(50, 2.6)
>>> pronounce_number(41, "lb"), pronounce_fraction("3/4", "lb"), pronounce_fraction("4/2", "lb")
('eenavéierzeg', 'dräi Véierel', 'zwee')

```

## Germanic compound numbers (de, nl, da, sv, fy)

These languages write a number as one compound word. The readers take the
compound as one number.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("einundzwanzig", "de"), extract_number("zweihundertdreiundvierzig", "de")
(21, 243)

>>> extract_number("eenentwintig", "nl"), extract_number("tweehonderddrieëntwintig", "nl")
(21, 223)
>>> extract_number("toogfyrre", "da"), extract_number("nihundredenioghalvfems", "da")
(42, 999)

>>> extract_number("tjugoen", "sv"), extract_number("etthundratjugotre", "sv"), extract_number("tvåtusen tjugotre", "sv")
(21, 123, 2023)
>>> extract_number("ienentweintich", "fy"), extract_number("twahûnderttrijeentweintich", "fy")
(21, 223)

```

Swedish also reads the spaced form. In German, Dutch, Danish and West Frisian, a
unit and a ten that `und`, `en` or `og` join with spaces read as two numbers.
`extract_number` gives the first one.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("tjugo en", "sv")
21

>>> extract_number("ein und zwanzig", "de"), extract_number("een en twintig", "nl")
(1, 1)
>>> extract_number("to og fyrre", "da"), extract_number("ien en tweintich", "fy")
(2, 1)

>>> extract_number("zwei hundert drei und vierzig", "de")
203

```

Diacritics and standard spellings read as follows.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("één", "nl"), extract_number("drieëntwintig", "nl")
(1, 23)

>>> extract_number("sân", "fy"), extract_number("hûndert", "fy"), extract_number("tûzen", "fy")
(7, 100, 1000)
>>> extract_number("sechstjin", "fy"), extract_number("sechstich", "fy")
(16, 60)

>>> extract_number("elleve", "da"), extract_number("halvtreds", "da"), extract_number("halvfjerds", "da")
(11, 50, 70)

```

## Czech

Hundreds and thousands decline. The writer and the reader use the declined
forms.

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> [pronounce_number(n, "cs") for n in (100, 200, 300, 500, 2000)]
['sto', 'dvě stě', 'tři sta', 'pět set', 'dva tisíce']
>>> extract_number("dvě stě", "cs"), extract_number("dva tisíce", "cs")
(200, 2000)

```

## Basque

Basque counts in twenties. The readers take the `-ta` joiner forms.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("hogeita bat", "eu"), extract_number("berrogeita hamar", "eu"), extract_number("laurogeita hemeretzi", "eu")
(21, 50, 99)

```

## Mirandese and Aragonese

`numbers_mwl.py` and `numbers_an.py` describe each language with a
`NumberVocabulary`. `RomanceNumberExtractor` in `util.py` speaks from that
description.

The Aragonese writer speaks 4, 8, 16, 21, 35 and 100 as below. Its ordinals from
4 use the `-eno` series. The reader also takes the variants `quatre`, `vente`
and `noranta`.

```python
>>> from ovos_number_parser import extract_number, pronounce_number, pronounce_ordinal
>>> [pronounce_number(n, "an") for n in (4, 8, 16, 21, 35, 100)]
['cuatre', 'ueito', 'deciséis', 'vintiún', 'trenta y cinco', 'cient']

>>> [extract_number(word, "an") for word in ("quatre", "vente", "noranta")]
[4, 20, 90]
>>> pronounce_ordinal(4, "an"), pronounce_ordinal(5, "an")
('cuatreno', 'cinqueno')

```

## Spanish and Catalan

The readers take the fused twenties, the irregular hundreds and the scale words.

```python
>>> from ovos_number_parser import extract_number
>>> [extract_number(text, "es") for text in ("veintiuno", "quinientos", "setecientos", "novecientos", "dos mil veintitrés")]
[21, 500, 700, 900, 2023]
>>> [extract_number(text, "ca") for text in ("vint-i-u", "dos mil vint-i-tres", "un milió")]
[21, 2023, 1000000]

```

## English

The reader takes `and` inside a number, and digit groups such as `1,000,000`. A
comma between two number words ends the number. Two groups of tens with no scale
word, such as `twenty twenty three`, are two numbers.

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("one hundred and one", "en"), extract_number("1,000,000", "en")
(101, 1000000)

>>> extract_number("two thousand, twenty three", "en"), extract_number("two thousand twenty three", "en")
(2000, 2023)
>>> extract_number("twenty twenty three", "en")
20

```

## Kabyle

Kabyle has two numeral systems: the pan-Amazigh cardinals and the numerals that
come from Algerian Arabic. The writer uses the Amazigh words from 0 to 10 and
the Arabic words above 10. The conjunction `u` joins the parts, with the unit
before the ten. The reader takes both systems, the feminine forms and spellings
without diacritics.

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> [pronounce_number(n, "kab") for n in (1, 2, 11, 20, 21, 100, 1000)]
['yiwen', 'sin', 'ḥḍac', 'ɛecrin', 'waḥed u ɛecrin', 'mya', 'alef']
>>> [extract_number(word, "kab") for word in ("yiwet", "snat", "hdac", "ɛecrin", "mya", "alef")]
[1, 2, 11, 20, 100, 1000]

```

"First" is `amezwaru`, or `tamezwarut` in the feminine. The other ordinals are
`wis` or `tis` and the cardinal.

The writer speaks whole numbers from 0 to 9999. `pronounce_fraction` has no
Kabyle fraction words: it reads a cardinal numerator and an ordinal
denominator. The sources of the forms are in the [references](#references).

## Persian

The reader and the writer use Persian script.

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> extract_number("بیست و یک", "fa"), pronounce_number(2.5, "fa")
(21, 'دو ممیز پنج')

```

The writer has words up to 10**18 - 1. From 10**18, a cardinal reads in
scientific form and an ordinal raises `NotImplementedError`.

## Known limits

Each row is a value that the library reads or speaks wrong, or does not speak.

### Reading

| Limit | Issue |
| :--- | :--- |
| A comma between two number words ends the number (English, Czech) | [numtag#157](https://github.com/TigreGotico/numtag/issues/157) |
| Kabyle `mraw u yiwen` reads as 10 | [numtag#168](https://github.com/TigreGotico/numtag/issues/168) |
| In many languages, a denominator word without a count, such as English "quarter", is no fraction | [numtag#262](https://github.com/TigreGotico/numtag/issues/262) |
| Danish `fire og tyve` reads as 4 | [numtag#253](https://github.com/TigreGotico/numtag/issues/253) |
| Basque `bi hamahiruren` (2/13) reads as 2 | [numtag#864](https://github.com/TigreGotico/numtag/issues/864) |
| The Hebrew ordinal `שני` reads as the cardinal 2 | [numtag#782](https://github.com/TigreGotico/numtag/issues/782) |
| Some Russian decimals do not read back | [numtag#848](https://github.com/TigreGotico/numtag/issues/848), [numtag#849](https://github.com/TigreGotico/numtag/issues/849) |
| An Arabic homograph such as `ميتين` reads as a number | [#553](https://github.com/OpenVoiceOS/ovos-number-parser/issues/553) |
| The Arabic variety readers miss some forms | [#534](https://github.com/OpenVoiceOS/ovos-number-parser/issues/534), [numtag#266](https://github.com/TigreGotico/numtag/issues/266) |
| Estonian: a part word of several words, such as `kahekümne kolmandikku`, reads as the wrong fraction | [numtag#815](https://github.com/TigreGotico/numtag/issues/815) |
| `numbers_to_digits` changes the half hour to a decimal in `es`, `ca`, `it`, `ast`, `an`, `oc` and French `demi-heure` | [#739](https://github.com/OpenVoiceOS/ovos-number-parser/issues/739) |
| `numbers_to_digits` leaves Devanagari and Bengali digits as written | [#625](https://github.com/OpenVoiceOS/ovos-number-parser/issues/625) |

```python
>>> from ovos_number_parser import extract_number, is_fractional
>>> extract_number("two thousand, twenty three", "en")
2000
>>> extract_number("tisíc, dvě stě třicet čtyři", "cs")
1000
>>> extract_number("mraw d yiwen", "kab"), extract_number("mraw u yiwen", "kab")
(11, 10)
>>> is_fractional("quarter", "en"), is_fractional("third", "en")
(False, False)
>>> extract_number("fire og tyve", "da")
4

```

### Speaking

| Limit | Issue |
| :--- | :--- |
| Some cardinals from 10**18 read in a rounded scientific form | [#733](https://github.com/OpenVoiceOS/ovos-number-parser/issues/733) |
| A large Hindi cardinal reads as wrong digits | [#654](https://github.com/OpenVoiceOS/ovos-number-parser/issues/654) |
| Some unicode-rbnf values come back as digits | [#544](https://github.com/OpenVoiceOS/ovos-number-parser/issues/544) |
| A `Decimal` with more digits than a `float` holds reads with wrong last digits | [#409](https://github.com/OpenVoiceOS/ovos-number-parser/issues/409) |
| Levantine feminine 12 and 13 read in the literary form | [#600](https://github.com/OpenVoiceOS/ovos-number-parser/issues/600) |
| Bosnian 1016 reads with the wrong word for 1000 | [#622](https://github.com/OpenVoiceOS/ovos-number-parser/issues/622) |
| The Dutch ordinal of a negative number or a decimal is not a string | [#699](https://github.com/OpenVoiceOS/ovos-number-parser/issues/699) |
| Azerbaijani: no word for 10**18 | [numtag#807](https://github.com/TigreGotico/numtag/issues/807) |
| Azerbaijani: 2.5 reads without the word `onda` | [numtag#804](https://github.com/TigreGotico/numtag/issues/804) |
| Azerbaijani: no scientific form | [numtag#805](https://github.com/TigreGotico/numtag/issues/805) |
| Bulgarian: ordinals of thousands and millions are two words | [numtag#758](https://github.com/TigreGotico/numtag/issues/758) |
| Bulgarian: decimal digits take the gender of the noun | [numtag#759](https://github.com/TigreGotico/numtag/issues/759) |
| Estonian: no word for 10**18, and no scientific form | [numtag#819](https://github.com/TigreGotico/numtag/issues/819) |
| Estonian: no part word of several words, so 1/21 reads as a decimal | [numtag#815](https://github.com/TigreGotico/numtag/issues/815) |
| Finnish: no word for 10**18, and no scientific form | [numtag#825](https://github.com/TigreGotico/numtag/issues/825) |
| Finnish: no part word for some denominators | [numtag#823](https://github.com/TigreGotico/numtag/issues/823) |
| Persian: a very small decimal reads as a run of zero words | [numtag#829](https://github.com/TigreGotico/numtag/issues/829) |
| Persian: the ordinal of 10**6 has no count word | [numtag#830](https://github.com/TigreGotico/numtag/issues/830) |
| Hebrew: no scientific form | [numtag#835](https://github.com/TigreGotico/numtag/issues/835) |
| Hungarian: no word for 10**18 | [numtag#810](https://github.com/TigreGotico/numtag/issues/810) |
| Hungarian: no scientific form | [numtag#811](https://github.com/TigreGotico/numtag/issues/811) |
| Slovak: no scientific form | [numtag#799](https://github.com/TigreGotico/numtag/issues/799) |
| Slovak: no word for 10**18 | [numtag#800](https://github.com/TigreGotico/numtag/issues/800) |
| Slovak: no fraction words for denominators past 10 or for improper halves | [numtag#801](https://github.com/TigreGotico/numtag/issues/801) |
| Slovak: the ordinal of 2000000 is two words | [numtag#802](https://github.com/TigreGotico/numtag/issues/802) |

## References

- Ryding, Karin C. (2005). A Reference Grammar of Modern Standard Arabic.
  Cambridge University Press. ch. 15.
- Nederlandse Taalunie, Taaladvies,
  [Aaneenschrijven van telwoorden](https://taaladvies.net/aaneenschrijven-van-telwoorden/)
  and "Klinkerbotsing".
- Wikipedia, [Kabyle language](https://en.wikipedia.org/wiki/Kabyle_language).
- Omniglot, [Numbers in Kabyle](https://www.omniglot.com/language/numbers/kabyle.htm).
- [Proposal for a formal Amazigh numeral system](https://anzart.github.io/kab-new-num-system/).

---
[← API reference](api.md) · [Home](index.md) · [Adding a language →](adding-a-language.md)
