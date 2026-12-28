"""Compare the tables and lists of the pages with the source, without running the package.

Run: python3 docs/check_examples.py
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_number_parser"
PAGES = ["README.md", "AGENTS.md", "docs/index.md", "docs/uses.md", "docs/api.md",
         "docs/languages.md", "docs/adding-a-language.md", "docs/migration.md"]
FAILURES = []


def parse(path):
    return ast.parse((ROOT / path).read_text(encoding="utf-8"))


def constant(tree, name):
    """The value of a module-level constant: its strings, or its dict keys."""
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else \
            [node.target] if isinstance(node, ast.AnnAssign) else []
        if any(isinstance(t, ast.Name) and t.id == name for t in targets):
            value = node.value
            if isinstance(value, ast.Call):
                value = value.args[0]
            if isinstance(value, ast.Dict):
                return [ast.literal_eval(k) for k in value.keys]
            return ast.literal_eval(value)
    sys.exit(f"constant {name} not found")


def check(label, shown, actual):
    if shown != actual:
        FAILURES.append(f"{label}: the page has {shown!r}, the source has {actual!r}")


INIT = parse("ovos_number_parser/__init__.py")
READERS = parse("ovos_number_parser/numtag_readers.py")
WRITERS = parse("ovos_number_parser/numtag_writers.py")
ARABIC = parse("ovos_number_parser/numbers_ar.py")
UTIL = parse("ovos_number_parser/util.py")
TABLE = parse("docs/support_table.py")

NUMTAG_LANGS = set(constant(READERS, "NUMTAG_LANGS"))
NUMTAG_WRITERS = set(constant(WRITERS, "NUMTAG_WRITERS"))
MODULES = {p.stem.removeprefix("numbers_") for p in PKG.glob("numbers_*.py")}


def text(page):
    return (ROOT / page).read_text(encoding="utf-8")


def rows(page, header):
    """The body rows of the table whose header row starts with ``header``."""
    lines = text(page).splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith(header)), None)
    if start is None:
        sys.exit(f"{page}: no table {header!r}")
    found = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        found.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return found


def codes(cell):
    return set(re.findall(r"`([a-z]{2,3})`", cell))


def signatures():
    actual = {}
    for node in INIT.body:
        if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
            continue
        args = node.args.args
        defaults = [None] * (len(args) - len(node.args.defaults)) + node.args.defaults
        parts = [a.arg if d is None else f"{a.arg}={ast.unparse(d)}" for a, d in zip(args, defaults)]
        actual[node.name] = f"{node.name}({', '.join(parts)})"
    shown = dict((m[1], m[0]) for m in re.findall(r"^## `((\w+)\(.*\))`$", text("docs/api.md"), re.M))
    for name, signature in actual.items():
        check(f"signature of {name}", shown.get(name), signature)
    check("functions with a signature", sorted(shown), sorted(actual))
    print(f"signatures compared: {len(actual)}")


def support_table():
    leaders = constant(TABLE, "LEADERS")
    names = dict(zip(constant(TABLE, "NAMES"), ast.literal_eval(next(
        n.value for n in TABLE.body if isinstance(n, ast.Assign) and n.targets[0].id == "NAMES")).values()))
    leader_codes = {code for _, code, _ in leaders}
    expected = [(tag, name, code) for tag, code, name in leaders]
    expected += [(code, names.get(code), code) for code in sorted(NUMTAG_LANGS - leader_codes)]
    shown = rows("docs/languages.md", "| Tag |")
    check("tags of the support table", [r[0] for r in shown], [f"`{tag}`" for tag, _, _ in expected])
    for row, (tag, name, code) in zip(shown, expected):
        writer = "numtag" if code in NUMTAG_WRITERS else "module" if code in MODULES else "unicode-rbnf"
        check(f"row {tag}", row[1:4], [name, "yes" if code in NUMTAG_LANGS else "no", writer])
    print(f"support table rows compared: {len(shown)} (tag, name, reads, writer)")


def argument_table():
    dispatch = next(n for n in INIT.body
                    if isinstance(n, ast.FunctionDef) and n.name == "_pronounce_number_dispatch")
    numtag_digits = next(
        set(ast.literal_eval(n.test.comparators[0])) for n in ast.walk(dispatch)
        if isinstance(n, ast.IfExp) and ast.unparse(n.body) == "digits")
    takes_digits = numtag_digits | set(constant(INIT, "_ENGINES"))
    digit_default = set(constant(INIT, "_DEFAULT_DIGIT_PRONUNCIATION"))
    genders = next(n.value for n in INIT.body
                   if isinstance(n, ast.Assign) and n.targets[0].id == "_DEFAULT_GENDERS")
    gender = {ast.literal_eval(k): v.attr for k, v in zip(genders.keys, genders.values)}
    expected = [
        set(constant(INIT, "_LONG_SCALE_LANGS")),
        takes_digits & digit_default,
        takes_digits - digit_default,
        set(constant(INIT, "_SCIENTIFIC_MODE")),
        {code for code, value in gender.items() if value == "FEMININE"},
        {code for code, value in gender.items() if value == "NEUTRAL"},
        set(constant(INIT, "_INFINITY_WORDS")),
        set(constant(INIT, "_COMPLEX_CONNECTIVES")),
    ]
    shown = rows("docs/api.md", "| Behaviour |")
    check("number of behaviour rows", len(shown), len(expected))
    for row, actual in zip(shown, expected):
        cell = row[1]
        if row[0].startswith("Long scale"):
            check("numtag in the long scale row", "numtag" in row[0], True)
        check(row[0], sorted(codes(cell)), sorted(actual))
    print(f"argument rows compared: {len(shown)}")


def enums():
    actual = {node.name: [s.targets[0].id for s in node.body if isinstance(s, ast.Assign)]
              for node in UTIL.body
              if isinstance(node, ast.ClassDef) and any(ast.unparse(b) == "Enum" for b in node.bases)}
    shown = {r[0].strip("`"): re.findall(r"`(\w+)`", r[1]) for r in rows("docs/api.md", "| Enum |")}
    check("enums", shown, actual)
    print(f"enums compared: {len(actual)}")


def arabic_lects():
    found = re.search(r"The tables are for (.*?)\.\n\n", text("docs/languages.md"), re.S)
    check("Arabic lect tables", sorted(codes(found[1])), sorted(constant(ARABIC, "AR_LECT_FORMS")))
    print("Arabic lect list compared")


def counts():
    parity = constant(parse("tests/test_lang_parity.py"), "LANGS")
    seen = 0
    for page in PAGES:
        body = text(page)
        for number in re.findall(r"reads\s+(\d+)\s+languages", body):
            check(f"{page}: languages read", int(number), len(NUMTAG_LANGS))
            seen += 1
        for number in re.findall(r"(\d+)\s+languages\s+of\s+the\s+parity\s+test", body):
            check(f"{page}: parity languages", int(number), len(parity))
            seen += 1
    print(f"language counts compared: {seen}")


def names_and_paths():
    """Each name a page imports from the package exists, and each mapped path exists."""
    modules = {"ovos_number_parser": INIT,
               "ovos_number_parser.util": UTIL,
               "ovos_number_parser.numtag_readers": READERS}
    seen = 0
    for page in PAGES:
        for module, imported in re.findall(r"^(?:>>> )?from (ovos_number_parser[\w.]*) import (.+)$",
                                           text(page), re.M):
            tree = modules[module]
            defined = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
            defined |= {a.asname or a.name for n in tree.body if isinstance(n, ast.ImportFrom)
                        for a in n.names}
            for name in imported.split(","):
                check(f"{page}: {module}.{name.strip()} exists", name.strip() in defined, True)
                seen += 1
    for row in rows("AGENTS.md", "| Path |"):
        for path in re.findall(r"`([^`]+)`", row[0]):
            check(f"AGENTS.md: {path} exists", (ROOT / path).exists(), True)
            seen += 1
    print(f"imported names and mapped paths compared: {seen}")


if __name__ == "__main__":
    signatures()
    support_table()
    argument_table()
    enums()
    arabic_lects()
    counts()
    names_and_paths()
    for failure in FAILURES:
        print(failure)
    print(f"differences: {len(FAILURES)}")
    sys.exit(1 if FAILURES else 0)
