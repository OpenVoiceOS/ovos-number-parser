import contextlib
import doctest
import io
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCS = sorted(p for p in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]
              if ">>>" in p.read_text(encoding="utf-8"))
FLAGS = doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE


@pytest.mark.parametrize("path", DOCS, ids=lambda p: p.name)
def test_examples_in_the_docs_give_the_output_they_show(path):
    text = re.sub(r"^```.*\n", "", path.read_text(encoding="utf-8"), flags=re.M)
    test = doctest.DocTestParser().get_doctest(text, {}, path.name, str(path), 0)
    out = io.StringIO()
    runner = doctest.DocTestRunner(optionflags=FLAGS)
    with contextlib.redirect_stdout(out):
        runner.run(test)
    assert runner.failures == 0, out.getvalue()


def test_readme_prints_what_its_comments_say():
    namespace = {}
    for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        if re.match(r"(from |import )", line):
            exec(line, namespace)
        elif line.startswith("print("):
            expression, _, shown = line[len("print("):].rpartition(")  # ")
            assert str(eval(expression, namespace)) == shown, line
