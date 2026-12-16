# Language notes
<!-- agent-hint
covers: the 51 languages that read through numtag, the 4 that have a writer module, how their codes route, and the rules of single languages
source: ovos_number_parser/numtag_readers.py:NUMTAG_LANGS, ovos_number_parser/__init__.py (dispatchers), ovos_number_parser/numbers_<code>.py, docs/support_table.py
generated: the support table, by docs/support_table.py
verify: sed '/^\x60\x60\x60/d' docs/languages.md | .venv/bin/python -I -m doctest -o ELLIPSIS -o NORMALIZE_WHITESPACE /dev/stdin && diff <(.venv/bin/python -I docs/support_table.py) <(sed -n '/^| Tag /,/^$/p' docs/languages.md | sed '$d')
see: api.md, adding-a-language.md, ../README.md
-->

This page lists the languages and shows how their codes are read and spoken.
It then gives the rules of single languages and the known gaps.

## Support table

[numtag](https://github.com/TigreGotico/numtag) reads 51 languages. The codes
are in `NUMTAG_LANGS` in `ovos_number_parser/numtag_readers.py`. The functions
`extract_number`, `extract_number_spans`, `numbers_to_digits`, `is_fractional`
and `is_ordinal` follow this route. Writers speak numbers: a `numbers_<code>` module in this package speaks a language, or numtag speaks it (the languages in `NUMTAG_WRITERS`), and unicode-rbnf speaks seven of the other eight. English ordinals also come from unicode-rbnf.

`docs/support_table.py` builds the table below by calling the library. A `yes`
in a speaking column means the call returns words and no digit for 21, for the
ordinal 21 and for the fraction 1/2. Languages with a language leader come
first. A regional tag such as `pt-BR` reads and speaks through the language of
its first subtag, with regional forms where the language has them.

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
| `ar` | Arabic | yes | numtag | yes | yes | yes |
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
| `lt` | Lithuanian | yes | unicode-rbnf | yes | no | no |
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
| `tr` | Turkish | yes | numtag | yes | yes | yes |
| `uk` | Ukrainian | yes | numtag | yes | yes | yes |
| `zh` | Chinese | yes | unicode-rbnf | yes | yes | yes |

Run `python docs/support_table.py` to print the table again.

A tag with a region uses the language of its first subtag. `no` reads as `nb`,
`azj` as `az`, `ekk` as `et` and `pes` as `fa`. Every tag for which linguatag's
`is_arabic_variety` is true (`arb`, `ars`, `acw`, `afb`, `arz`, `apc`, `ajp`,
`acm`, `ary`, `aeb`, `ayl`, `acy`, `pga` and the other Arabic varieties) is
Arabic. It reads and speaks with the numtag lexicon of its code: `ars`, `acw`,
`afb`, `arz`, `apc` (and `ajp`), `ary`, `aeb` and `arq` have a lexicon of their
own, and every other variety uses `ar`. `zsm` reads as `ms`. linguatag decides which language a tag names.

## Languages with no writer module

This package has no writer module for 46 of the 51 languages. The command prints
them. It skips Malay, which numtag speaks.

```python
>>> from importlib.util import find_spec
>>> from ovos_number_parser.numtag_readers import NUMTAG_LANGS
>>> sorted(code for code in NUMTAG_LANGS if code != "ms" and not find_spec(f"ovos_number_parser.numbers_{code}"))
['ar', 'ast', 'az', 'bg', 'bn', 'ca', 'cs', 'da', 'de', 'el', 'en', 'eo', 'es', 'et', 'eu', 'fa', 'fi', 'fr', 'fy', 'gl', 'he', 'hi', 'hr', 'hu', 'id', 'it', 'ja', 'lt', 'mt', 'mwr', 'nb', 'ne', 'nn', 'oc', 'pl', 'pt', 'ro', 'ru', 'sk', 'sl', 'sq', 'sr', 'sv', 'tr', 'uk', 'zh']

```

The writer modules and the languages without one add up to the 51 languages. Malay has no module and numtag speaks it.

```python
>>> from pathlib import Path
>>> import ovos_number_parser
>>> modules = list(Path(ovos_number_parser.__file__).parent.glob("numbers_*.py"))
>>> len(modules), len(NUMTAG_LANGS) - len(modules) - 1
(4, 46)

```

The five reading functions read these languages.

```python
>>> from ovos_number_parser import extract_number, numbers_to_digits
>>> extract_number("En la urbo loĝas tridek homoj.", "eo")
30
>>> numbers_to_digits("今年公司卖出二百四十七台电脑。", "zh")
'今年公司卖出247台电脑。'

```

numtag answers `pronounce_number` and `pronounce_ordinal` for `ar`, `az`, `bg`, `bn`, `ca`, `cs`, `da`, `de`, `es`, `et`, `fa`, `fi`, `fy`, `he`, `hi`, `hu`, `id`, `it`,
`ms`, `mwr`, `ne`, `pl`, `pt`, `ro`, `ru`, `sk`, `sl`, `sv`, `tr` and `uk`. For a value that numtag refuses, Hindi, Italian and Nepali fall back to
unicode-rbnf, and Bengali and Marwari raise `NotImplementedError`. An Arabic ordinal of 0, a negative number, a fraction or a value from 10**18 raises it too, with `pronounce_ordinal` and with `pronounce_number(..., ordinals=True)`. An Indonesian or Malay ordinal that numtag refuses (0, a negative number, a fraction) raises it too, and so does a Bulgarian ordinal that numtag refuses (0, a fraction, a value past the maximum), and so does an Azerbaijani ordinal from 10**18 (neither numtag nor unicode-rbnf has one), and so does a Czech, Danish, German, Polish, Portuguese, Romanian, Slovak, Slovenian, Swedish, Turkish or Ukrainian ordinal that numtag refuses (a fraction, and for Czech, Danish, German, Portuguese, Romanian, Slovak, Slovenian, Swedish, Turkish and Ukrainian a value past the maximum, and for Romanian 0 and a negative number). Bulgarian, Catalan, Czech, Danish, German, Spanish, Italian, Polish, Portuguese, Romanian, Slovak, Slovenian, Swedish, Turkish and Ukrainian read
a number past the numtag maximum in scientific form. Arabic and Azerbaijani read a cardinal from 10**18 in scientific form, rounded to the places: 10**18 + 5 is «واحد في عشرة أس ثمانية عشر». unicode-rbnf answers
`pronounce_number` for the other seven languages, and `pronounce_ordinal` for
`eo`, `ja`, `sr` and `zh` only. The [full function parity](#full-function-parity) does not cover
these 11 languages.

```python
>>> from ovos_number_parser import pronounce_number, pronounce_ordinal
>>> pronounce_number(21, "eo"), pronounce_ordinal(21, "eo")
('dudek unu', 'dudek unua')
>>> pronounce_number(21, "bn"), pronounce_ordinal(7, "bn")
('একুশ', 'সপ্তম')

```

## Germanic compound numbers (de, nl, da, sv, fy)

These languages write numbers as single compound words. numtag splits a
compound into its number words and evaluates the result, so the compound reads
as one number:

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

Only Swedish also reads the spaced form (`tjugo en` is 21). In the other four,
numtag reads a unit and a ten that `und`, `en` or `og` join as two numbers, and
`extract_number` gives the first: `ein und zwanzig` (de) is 1, `een en twintig` (nl) is 1,
`to og fyrre` (da) is 2, `ien en tweintich` (fy) is 1 and
`zwei hundert drei und vierzig` (de) is 203.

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

Dutch diacritics (`één`, `drieëntwintig`) are normalized before parsing.
West Frisian diacritics (`sân`, `hûndert`, `tûzen`) are likewise normalized,
and the standard spellings `sechstjin` and `sechstich` read as 16 and 60.
Danish reads the standard spellings `elleve`, `halvtreds` and `halvfjerds`
as 11, 50 and 70.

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

## Czech declensions

Hundreds and thousands decline: `sto`, `dvě stě`, `tři sta`, `pět set`,
`dva tisíce`. Both pronouncing and extraction use the declined forms.

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> [pronounce_number(n, "cs") for n in (100, 200, 300, 500, 2000)]
['sto', 'dvě stě', 'tři sta', 'pět set', 'dva tisíce']
>>> extract_number("dvě stě", "cs"), extract_number("dva tisíce", "cs")
(200, 2000)

```

## Basque vigesimal counting

Basque counts in twenties. The `-ta` joiner forms are understood when
extracting: `hogeita bat` (20 + 1 = 21), `berrogeita hamar` (40 + 10 = 50),
`laurogeita hemeretzi` (80 + 19 = 99).

```python
>>> from ovos_number_parser import extract_number
>>> extract_number("hogeita bat", "eu"), extract_number("berrogeita hamar", "eu"), extract_number("laurogeita hemeretzi", "eu")
(21, 50, 99)

```

## Romance languages (pt, mwl, an)

Portuguese, Mirandese and Aragonese share a declarative `NumberVocabulary` + `RomanceNumberExtractor` implementation in `ovos_number_parser.util`. Each language is described by its vocabulary (units, tens, hundreds, scales, ordinals, fractions, gender rules and joiner placement). The shared engine does the speaking for all of them. Numtag reads their numbers.

Portuguese distinguishes European and Brazilian variants (`pt-PT` reads
16 as `dezasseis`, `pt-BR` as `dezesseis`) and inflects `um/uma`,
`dois/duas` and the hundreds (`duzentos/duzentas`) for grammatical gender.

```python
>>> from ovos_number_parser import pronounce_number
>>> pronounce_number(16, "pt-PT"), pronounce_number(16, "pt-BR")
('dezasseis', 'dezesseis')

```

Aragonese pronounces 4, 8, 16, 21, 35 and 100 as `cuatre`, `ueito`,
`deciséis`, `vintiún`, `trenta y cinco` and `cient`. It reads the variants
`quatre`, `vente` and `noranta` as 4, 20 and 90. Ordinals use the `-eno`
series (`cuatreno`, `cinqueno`).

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

`es` and `ca` handle fused twenties (`veintiuno`, `vint-i-u`), the irregular
hundreds (`quinientos`, `setecientos`, `novecientos`), scale words including
`millón/millones` and `milió/milions`, and additive continuations such as
`dos mil veintitrés`.

```python
>>> from ovos_number_parser import extract_number
>>> [extract_number(text, "es") for text in ("veintiuno", "quinientos", "setecientos", "novecientos", "dos mil veintitrés")]
[21, 500, 700, 900, 2023]
>>> [extract_number(text, "ca") for text in ("vint-i-u", "dos mil vint-i-tres", "un milió")]
[21, 2023, 1000000]

```

## English

`extract_number` understands the `and` connector inside a number
(`one hundred and one` = 101) and digit grouping (`1,000,000`). A comma
between two number words ends the number: `two thousand, twenty three` reads
as 2000, and `two thousand twenty three` reads as 2023.

`extract_number("twenty twenty three", "en")` is 20. numtag reads the words as
two numbers, 20 and 23, and a year grammar that joins them is the job of the
caller.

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

Kabyle carries two numeral systems: the pan-Amazigh cardinals (`yiwen`, `sin`, `kṛaḍ`, ... `mraw`) and the Algerian-Arabic borrowed numerals used for everyday counting above ten (`ḥḍac` = 11, `ɛecrin` = 20, `mya` = 100, `alef` = 1000). Pronunciation uses the Amazigh forms for 0-10 and the Arabic-derived forms above ten, joining compounds with the conjunction `u` with the unit before the ten (`waḥed u ɛecrin` = 21). Extraction accepts both systems, feminine forms (`yiwet`, `snat`) and diacritic-stripped spellings (`hdac` = 11).

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> [pronounce_number(n, "kab") for n in (1, 2, 11, 20, 21, 100, 1000)]
['yiwen', 'sin', 'ḥḍac', 'ɛecrin', 'waḥed u ɛecrin', 'mya', 'alef']
>>> [extract_number(word, "kab") for word in ("yiwet", "snat", "hdac", "ɛecrin", "mya", "alef")]
[1, 2, 11, 20, 100, 1000]

```

Ordinals use `amezwaru` (f. `tamezwarut`) for "first" and `wis`/`tis` +
cardinal otherwise. The only attested fraction noun is `azgen` (half).

Pronunciation spans 0 to 9999. A larger number raises `OverflowError`. The
minus word, a decimal-separator word, ordinal suffix forms, larger scale words
and further fraction nouns are not reliably attested, so the writer omits them.

## Persian

Numbers are written and parsed in Persian script (`بیست و یک` = 21). Both
extraction and pronunciation cover units through millions. Pronunciation reads
2.5 as `دو ممیز پنج`; `دو و نیم` is a variant of numtag.

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> extract_number("بیست و یک", "fa"), pronounce_number(2.5, "fa")
(21, 'دو ممیز پنج')

```

## Known gaps

Each reading gap below is a value that numtag reads wrong, with the issue that
tracks it. The examples that follow show the real output.

- A comma between two number words ends the number in English and Czech.
  `pronounce_number(2023, "en")` writes `two thousand, twenty three`, and
  `extract_number` reads that text as 2000. Czech `tisíc, dvě stě třicet čtyři`
  reads as 1000
  ([numtag#157](https://github.com/TigreGotico/numtag/issues/157)).

- Kabyle `mraw u yiwen` reads as 10, not 11. The issue lists the same joiner
  problem for the form with `d`
  ([numtag#168](https://github.com/TigreGotico/numtag/issues/168)).

- A denominator word without a count is no fraction. `is_fractional("quarter", "en")`
  is `False`, and so is `is_fractional("third", "en")`, which reads as the
  ordinal 3
  ([numtag#262](https://github.com/TigreGotico/numtag/issues/262)).

- Malay `dua koma lima` reads as 2, because numtag takes `perpuluhan` as the
  only spoken decimal marker
  ([numtag#265](https://github.com/TigreGotico/numtag/issues/265)).

- Danish `fire og tyve` reads as 4
  ([numtag#253](https://github.com/TigreGotico/numtag/issues/253)).

- An Arabic variety with no lexicon of its own reads only the colloquial words
  that `ar` has ([numtag#266](https://github.com/TigreGotico/numtag/issues/266)).
  The `apc` and `ary` lexicons read `تنين` ("dragon") and `التنين` as 2 out of a
  number context ([numtag#907](https://github.com/TigreGotico/numtag/issues/907)).
  A homograph such as `ميتين` reads as a number
  ([ovos-number-parser#553](https://github.com/OpenVoiceOS/ovos-number-parser/issues/553)).

The writing gaps are:

- `pronounce_ordinal` gives a cardinal for Turkish hundreds such as 200 and 500 ([ovos-number-parser#559](https://github.com/OpenVoiceOS/ovos-number-parser/issues/559)).
- The Ukrainian writer speaks the short scale only: with `Scale.LONG`, 10**12 is still «один трильйон».
- A Bulgarian ordinal with a count before its scale word is two words: 2000 is «две хиляден» and 10**7 is «десет милионен» ([numtag#758](https://github.com/TigreGotico/numtag/issues/758)).
- With a feminine `gender`, a Bulgarian decimal puts the gender on the digits after the decimal mark: 3.142 is «три цяло и една четири две» ([numtag#759](https://github.com/TigreGotico/numtag/issues/759)).
- The Slovak writer has no scientific form ([numtag#799](https://github.com/TigreGotico/numtag/issues/799)) and no word from 10**18: 10**18 reads «jeden krát desať na mocninu osemnásť» ([numtag#800](https://github.com/TigreGotico/numtag/issues/800)).
- The Slovak fraction writer has no part word for a denominator past 10 and no improper half: 1/11 is «jeden jedenásty» and 5/2 is «päť druhý» ([numtag#801](https://github.com/TigreGotico/numtag/issues/801)).
- A Slovak ordinal with a count before a scale word is two words, with no source: 2000000 is «dva miliónty» and 5000000 is «päť miliónty», while 2000 is the one word «dvojtisíci» ([numtag#802](https://github.com/TigreGotico/numtag/issues/802)).
- The Azerbaijani writer has no word for 10**18: a cardinal reads in scientific form and an ordinal raises `NotImplementedError` ([numtag#807](https://github.com/TigreGotico/numtag/issues/807)).
- The Azerbaijani decimal reads each digit after «tam» with no source: 2.5 is «iki tam beş», and the source prints «iki tam onda beş» ([numtag#804](https://github.com/TigreGotico/numtag/issues/804)).
- The Azerbaijani writer has no scientific form: `scientific=True` gives the plain number below 10**18, and a small value loses its mantissa: 0.00015 reads «sıfır tam sıfır sıfır sıfır iki» ([numtag#805](https://github.com/TigreGotico/numtag/issues/805)).
- The Hungarian writer has no word for 10**18: a cardinal reads as a digit string with commas and an ordinal raises `NotImplementedError` ([numtag#810](https://github.com/TigreGotico/numtag/issues/810)).
- The Hungarian writer has no scientific form: `scientific=True` gives the plain number, and 5e-324 reads with the English connective «times ten to the power of» ([numtag#811](https://github.com/TigreGotico/numtag/issues/811)).
- The Estonian writer has no word for 10**18: a cardinal reads as a digit string with commas and an ordinal raises `NotImplementedError`. `scientific=True` gives the plain number, and 1.5e-25 reads with 25 words «null» ([numtag#819](https://github.com/TigreGotico/numtag/issues/819)).
- The Estonian writer refuses a part word of several words: 1/21 reads «üks kahekümne esimene», the cardinal and the ordinal of the denominator ([numtag#815](https://github.com/TigreGotico/numtag/issues/815)).
- The Estonian writer refuses an even half: 4/2 reads «kaks», the value, through the fraction fallback ([numtag#818](https://github.com/TigreGotico/numtag/issues/818)).
- The Estonian writer writes no ordinal below 0 and none of a fraction: `pronounce_ordinal` raises `NotImplementedError`.
- The Finnish writer has no word for 10**18: a cardinal reads as a digit string with commas and an ordinal raises `NotImplementedError`. `scientific=True` gives the plain number, and 1.5e-25 reads with 25 words «nolla» ([numtag#825](https://github.com/TigreGotico/numtag/issues/825)).
- The Finnish writer refuses a part word for the denominators 21, 22, 101 to 999, 10**4 and 10**5: 1/21 reads «yksi kahdeskymmenesensimmäinen», the cardinal and the ordinal of the denominator ([numtag#823](https://github.com/TigreGotico/numtag/issues/823)).
- The Finnish writer refuses an even half: 4/2 reads «kaksi», the value, through the fraction fallback ([numtag#824](https://github.com/TigreGotico/numtag/issues/824)).
- The Finnish writer puts a space after «tuhat» and «tuhannes»: 1001 reads «tuhat yksi», where the joined «tuhatyksi» is a variant ([numtag#822](https://github.com/TigreGotico/numtag/issues/822)).
- The Finnish writer writes no ordinal of a fraction: `pronounce_ordinal` raises `NotImplementedError`.
- The Persian writer stops at 10**18 - 1: a cardinal from 10**18 reads in scientific form («یک ضربدر ده به توان هجده») and an ordinal raises `NotImplementedError`.
- The Persian writer reads a float smaller than 1e-11 as a run of «صفر» words, not in scientific form ([numtag#829](https://github.com/TigreGotico/numtag/issues/829)).
- The Persian ordinal of 10**6 is the bare «میلیونم»; the former writer said «یک میلیونم» ([numtag#830](https://github.com/TigreGotico/numtag/issues/830)).
- The Persian writer writes no ordinal below 0 and none of a fraction: `pronounce_ordinal` raises `NotImplementedError`.
- The Hebrew writer has no scientific form: `scientific=True` reads the plain number, and a cardinal from 10**18 reads in a rounded scientific form ([numtag#835](https://github.com/TigreGotico/numtag/issues/835)).
- The Hebrew writer stops at 10**18 - 1: an ordinal from 10**18 raises `NotImplementedError`.
- When numtag refuses a fraction, `pronounce_fraction` reads an odd half as the whole part and the tail of 0.5 («אלף נקודה חמש» for 2001/2 in Hebrew) and any other fraction as its decimal value rounded to three places. It raises `NotImplementedError` from 10**18 and below 0.0005. Where numtag speaks the fraction, its words stay.
- The Hebrew reader takes the masculine ordinal «שני» for the cardinal 2 ([numtag#782](https://github.com/TigreGotico/numtag/issues/782)).
- The Hebrew writer writes no ordinal of a fraction: `pronounce_ordinal` raises `NotImplementedError`.
- The Frisian writer stops at 10**18 - 1: a cardinal or an ordinal from 10**18 raises `NotImplementedError`, because unicode-rbnf has no Frisian rule set.
- The Frisian writer writes no ordinal below 0 and none of a fraction: `pronounce_ordinal` raises `NotImplementedError`.
- numtag refuses a Frisian fraction with a numerator above 19 or a denominator above 100, because its reader takes a round numerator before a part word for an ordinal ([numtag#796](https://github.com/TigreGotico/numtag/issues/796), [numtag#797](https://github.com/TigreGotico/numtag/issues/797)). `pronounce_fraction` then reads the value as a decimal: 20/3 is «seis komma seis seis sân».
- The Russian writer stops at 10**18 - 1: an ordinal from 10**18 raises `NotImplementedError`.
- The numtag reader does not read a Basque count before a part word of 13 to 19 as a fraction: «bi hamahiruren» (2/13) reads as 2 ([numtag#864](https://github.com/TigreGotico/numtag/issues/864)).
- The numtag reader does not read back a Russian decimal with a thousands word in the numerator ([numtag#848](https://github.com/TigreGotico/numtag/issues/848)) or a decimal in the dative or instrumental case ([numtag#849](https://github.com/TigreGotico/numtag/issues/849)).
- Some rbnf values come back as digits ([ovos-number-parser#544](https://github.com/OpenVoiceOS/ovos-number-parser/issues/544)).
- A `Decimal` with more digits than a `float` holds speaks wrong last digits ([ovos-number-parser#409](https://github.com/OpenVoiceOS/ovos-number-parser/issues/409)).

```python
>>> from ovos_number_parser import extract_number, pronounce_number
>>> extract_number("two thousand, twenty three", "en")
2000

>>> extract_number("tisíc, dvě stě třicet čtyři", "cs")
1000
>>> extract_number("mraw d yiwen", "kab"), extract_number("mraw u yiwen", "kab")
(11, 10)

>>> from ovos_number_parser import is_fractional
>>> is_fractional("quarter", "en"), is_fractional("third", "en")
(False, False)

>>> extract_number("dua koma lima", "ms"), extract_number("dua perpuluhan lima", "ms")
(2, 2.5)
>>> extract_number("fire og tyve", "da")
4

```

## Full function parity

Each of the 40 languages of the parity test provides every public function. Where a language
has no hand-written implementation, a generic fallback fills in:

- `pronounce_fraction` reuses the language's `nice_number` fraction wording (which carries its plural/declension rules) and spells out any digits. The Slavic languages use feminine numerators (`dvě třetiny`). Denominators outside the language's fraction vocabulary fall back to "cardinal numerator + ordinal denominator".

- `pronounce_ordinal` uses [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf)
  for English and for a few values of other languages (see
  `pronounce_ordinal` in the [API reference](api.md)).
  `pronounce_number` reads a value past the scale table of a writer in
  scientific form: `pronounce_number(10**100, "de")` is
  `'eins mal zehn hoch einhundert'`.

The parity guarantee is enforced by `tests/test_lang_parity.py`, which runs
every public function against each of those 40 languages.

---
[← API reference](api.md) · [Home](index.md) · [Adding a language →](adding-a-language.md)
