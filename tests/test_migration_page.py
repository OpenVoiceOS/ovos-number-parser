"""docs/migration.md names each public function, and the import warns with its address."""
import inspect
import re
import subprocess
import sys
from pathlib import Path

import ovos_number_parser

PAGE = (Path(__file__).resolve().parent.parent / "docs" / "migration.md").read_text(encoding="utf-8")


def test_the_page_names_each_public_function():
    public = {name for name, value in vars(ovos_number_parser).items()
              if inspect.isfunction(value) and value.__module__ == "ovos_number_parser"
              and not name.startswith("_")}
    assert "extract_number" in public
    assert public - set(re.findall(r"\w+", PAGE)) == set()


def test_the_import_warns_with_the_address_of_the_page():
    probe = subprocess.run([sys.executable, "-W", "always::DeprecationWarning", "-c", "import ovos_number_parser"],
                           capture_output=True, text=True, check=True)
    lines = [line for line in probe.stderr.splitlines() if "ovos-number-parser is deprecated" in line]
    assert len(lines) == 1
    assert lines[0].startswith("<string>:1: DeprecationWarning")
    assert lines[0].endswith("ovos-number-parser/blob/dev/docs/migration.md")
