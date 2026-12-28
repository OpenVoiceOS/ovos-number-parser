# ovos-number-parser: agent guide
<!-- agent-hint
covers: the purpose, repository map, test commands and enforced rules of ovos-number-parser
source: ovos_number_parser/__init__.py, pyproject.toml, .github/workflows/unit_tests.yml, tests/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md, docs/api.md, docs/languages.md, docs/adding-a-language.md
-->

`ovos-number-parser` reads the numbers in a text and speaks numbers as words.
numtag replaces it for new code. Read
[docs/index.md](docs/index.md) before a change.

## Repository map

| Path | Holds |
|---|---|
| `ovos_number_parser/__init__.py` | The public functions and the dispatch by language |
| `ovos_number_parser/numtag_readers.py` | `NUMTAG_LANGS` and the numtag readers |
| `ovos_number_parser/numtag_writers.py` | `NUMTAG_WRITERS` and the call to `numtag.spell` |
| `ovos_number_parser/numbers_ar.py` | The Arabic writer (also `numbers_an.py`, `numbers_kab.py`, `numbers_mwl.py`, `numbers_nl.py`) |
| `ovos_number_parser/util.py` | `NumberVocabulary`, `RomanceNumberExtractor` and the enums |
| `tests/` | The test suite |
| `tests/numtag_xfail.json` | Strict xfails, each with its issue URL |
| `docs/` | The documentation, `support_table.py` and `check_examples.py` |
| `examples/` | Runnable scripts |
| `benchmarks/` | The ICU and num2words harnesses |

## Setup and tests

`.github/workflows/unit_tests.yml` installs the package and runs `pytest` on a
pull request to `dev`. A pull request that changes only paths in its
`paths-ignore` list, such as `README.md` or `.github/`, starts no run, so run the
tests locally. The first three commands are the same steps with uv. No workflow
runs `docs/check_examples.py`, so run it after a change to the docs or to a
table in the code:

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest pytest-timeout pytest-cov
.venv/bin/python -m pytest --cov=ovos_number_parser tests
python3 docs/check_examples.py
```

The repository has no lint workflow.

## Rules that tests enforce

1. `tests/test_docs_doctests.py` runs each `>>>` example in the README and in
   `docs/`, and each `print` line of the README against its comment. A README
   line that starts with `from ` or `import ` is run as code.
2. `tests/test_lang_parity.py` calls each function that serves all languages,
   except `extract_number_spans`, for the 41 languages of the parity test.
3. `tests/test_numtag_routed_languages.py` holds the exact set of
   `NUMTAG_LANGS`.
4. A row in `tests/numtag_xfail.json` that passes fails the run
   (`tests/conftest.py`). Remove the row when numtag has the fix.
5. `tests/test_consumer_calls.py` holds the calls that other packages make.

## Rules of the repository

- Add language data to numtag, not here
  ([docs/adding-a-language.md](docs/adding-a-language.md)).
- Never edit `ovos_number_parser/version.py`. The release workflow changes it
  (`.github/workflows/release_workflow.yml`).
- A pull request title is a Conventional Commits message.
  `.github/workflows/conventional-label.yaml` labels the pull request from it.
- A merged pull request to `dev` publishes a prerelease
  (`release_workflow.yml`).
