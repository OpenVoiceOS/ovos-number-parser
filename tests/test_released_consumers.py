# SPDX-License-Identifier: Apache-2.0
"""Names that a released ovos-date-parser imports from this package.

ovos-date-parser 0.29.0, the newest stable release, imports these private
names at import time. Its metadata allows any ovos-number-parser below 1.0.0
and a release cannot be edited afterwards, so removing one of them makes
``import ovos_date_parser`` raise ImportError for everyone who installed it
(0.32.0a3 removed them: ``cannot import name '_tokenize_ar'``).
Keep them until that release is no longer installable from the range it allows.
"""
import importlib

import pytest

RELEASED_DATE_PARSER_IMPORTS = {
    "ovos_number_parser.numbers_ar": ["_tokenize_ar", "_parse_number_span", "_parse_ordinal_span"],
    "ovos_number_parser.numbers_de": ["is_number_de"],
    "ovos_number_parser.numbers_fa": ["_parse_sentence"],
    "ovos_number_parser.numbers_fr": ["_number_ordinal_fr", "_get_ordinal_fr", "_number_parse_fr"],
    "ovos_number_parser.numbers_kab": ["_normalize"],
    "ovos_number_parser.numbers_sv": ["_combine_adjacent_numbers"],
}


@pytest.mark.parametrize(
    "module,name",
    [(module, name) for module, names in RELEASED_DATE_PARSER_IMPORTS.items() for name in names],
)
def test_name_released_date_parser_imports_exists(module: str, name: str) -> None:
    """Each name ovos-date-parser 0.29.0 imports at import time is still defined."""
    assert hasattr(importlib.import_module(module), name)
