"""Falsifiable guard (L002): each pitch-name / note-letter table is WRITTEN in one module.

`theory_constant_single_home_test` counts definitions of a NAME, which cannot see the drift
this guard closes: until 2026-09-15 the sharp twelve-name tuple was re-typed in a dozen modules
under a dozen names (NOTE_NAMES, TONIC_NAMES, _PC, _PITCH, ...), KEY_PC's seventeen spellings in
seven, and the flat, mixed and letter tables two to four times each. So this compares VALUES.
Every literal tuple, list, dict and string in src/ and tools/ is evaluated, and one equal to a
consolidated table -- or to its index map, its inverse, or (for the letters) its joined string --
anywhere but common/constants_notation.py fails. A derivation (an import, `{**KEY_PC, ...}`, a
comprehension) is not a literal, which is exactly the single-home pattern.

Out of reach by design: a file carrying lawcheck's `# lawcheck: vendored` comment line (borrowed
code the laws do not retroactively govern), and tools/weave_prototype/, the vendored weave
demonstration laws.md E008 names as a fixed port spec.
"""
from __future__ import annotations

import ast
from pathlib import Path

from common.constants import (
    KEY_PC,
    NATURAL_PC,
    NOTE_LETTERS,
    PITCH_CLASS_NAMES,
    PITCH_CLASS_NAMES_FLAT,
    PITCH_CLASS_NAMES_MIXED,
)

_REPO: Path = Path(__file__).resolve().parents[1]
_HOME: Path = _REPO / "src" / "common" / "constants_notation.py"
_ROOTS: tuple[Path, ...] = (_REPO / "src", _REPO / "tools")
_VENDORED_TREE: Path = _REPO / "tools" / "weave_prototype"
# lawcheck_run.is_vendored's rule, restated: a comment line that starts with the marker.
_VENDORED_MARKER: str = "# lawcheck: vendored"


def _forms(table: tuple[str, ...]) -> list[object]:
    """Every literal shape a copy of a name table has taken: the tuple, a list, the index map
    (`{0: "C", ...}`) and the inverse (`{"C": 0, ...}`)."""
    return [table, list(table), dict(enumerate(table)), {name: i for i, name in enumerate(table)}]


_TABLES: dict[str, list[object]] = {
    "PITCH_CLASS_NAMES": _forms(PITCH_CLASS_NAMES),
    "PITCH_CLASS_NAMES_FLAT": _forms(PITCH_CLASS_NAMES_FLAT),
    "PITCH_CLASS_NAMES_MIXED": _forms(PITCH_CLASS_NAMES_MIXED),
    "NOTE_LETTERS": _forms(NOTE_LETTERS) + ["".join(NOTE_LETTERS)],
    "KEY_PC": [KEY_PC],
    "NATURAL_PC": [NATURAL_PC, {pc: letter for letter, pc in NATURAL_PC.items()}],
}
# A literal of any other length cannot equal a table; skipping it keeps the scan cheap.
_SIZES: frozenset[int] = frozenset(len(form) for forms in _TABLES.values() for form in forms)


def _is_literal(node: ast.AST) -> bool:
    """Built only of constants, tuples, lists and dicts: what `ast.literal_eval` takes without a
    name, a call, an f-string or a `**` unpacking."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, (ast.Tuple, ast.List)):
        return all(_is_literal(element) for element in node.elts)
    if isinstance(node, ast.Dict):
        return all(key is not None and _is_literal(key) for key in node.keys) and all(
            _is_literal(value) for value in node.values)
    return False


def _size(node: ast.AST) -> int:
    """The element count a table-shaped node would have (-1 for anything else)."""
    if isinstance(node, (ast.Tuple, ast.List)):
        return len(node.elts)
    if isinstance(node, ast.Dict):
        return len(node.keys)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return len(node.value)
    return -1


def _copies(*, source: str) -> list[tuple[int, str]]:
    """(line, table) for every literal in *source* equal to a consolidated table, sorted."""
    hits: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(source)):
        if _size(node) not in _SIZES or not _is_literal(node):
            continue
        value: object = ast.literal_eval(node)
        hits += [(node.lineno, name) for name, forms in _TABLES.items() if value in forms]
    return sorted(hits)


def _is_vendored(source: str) -> bool:
    return any(line.strip().startswith(_VENDORED_MARKER) for line in source.splitlines())


def _scanned() -> list[tuple[Path, str]]:
    """(path, source) for every .py under src/ and tools/ this guard governs."""
    paths: list[Path] = [path for root in _ROOTS for path in sorted(root.rglob("*.py"))
                         if path != _HOME and _VENDORED_TREE not in path.parents]
    sources: list[tuple[Path, str]] = [(path, path.read_text(encoding="utf-8")) for path in paths]
    return [(path, source) for path, source in sources if not _is_vendored(source)]


def check_each_pitch_table_is_written_once() -> None:
    offenders: list[str] = [f"{path.relative_to(_REPO)}:{line} re-types {name}"
                            for path, source in _scanned() for line, name in _copies(source=source)]
    assert not offenders, (
        "a consolidated pitch table is written outside common/constants_notation.py (L002):\n  "
        + "\n  ".join(offenders)
        + "\nDelete the copy and import the table from common.constants; derive any variant "
          "(an inverse, an extra spelling) from it rather than re-typing it.")


def check_the_guard_rejects_retyped_copies() -> None:
    """REJECT fixture: a copy under a new name, in each shape a real copy took."""
    planted: str = (
        '_PC = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")\n'
        '_LETTERS: str = "CDEFGAB"\n'
        '_BY_NAME = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7,\n'
        '            "G#": 8, "A": 9, "A#": 10, "B": 11}\n'
        '_ROOT = {0: "C", 1: "C#", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "F#", 7: "G", 8: "Ab",\n'
        '         9: "A", 10: "Bb", 11: "B"}\n'
        'def names():\n'
        '    return ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]\n')
    assert _copies(source=planted) == [
        (1, "PITCH_CLASS_NAMES"), (2, "NOTE_LETTERS"), (3, "PITCH_CLASS_NAMES"),
        (5, "PITCH_CLASS_NAMES_MIXED"), (8, "PITCH_CLASS_NAMES_FLAT")], _copies(source=planted)


def check_the_guard_accepts_the_single_home_pattern() -> None:
    """ACCEPT fixture: importing a table and deriving a variant from it is not a copy."""
    derived: str = (
        "from common.constants import KEY_PC, NOTE_LETTERS, PITCH_CLASS_NAMES\n"
        "_PC = PITCH_CLASS_NAMES\n"
        '_BY_NAME = {**KEY_PC, "B#": 0, "Fb": 4, "E#": 5, "Cb": 11}\n'
        "_INVERSE = {name: pc for pc, name in enumerate(PITCH_CLASS_NAMES)}\n"
        "_STEP = NOTE_LETTERS.index\n")
    assert _copies(source=derived) == [], _copies(source=derived)


def check_the_home_writes_every_table() -> None:
    """The home's exemption is not a hole: the scanner sees each table there, in its real form,
    so a table the guard could not recognise would fail here rather than pass vacuously."""
    found: set[str] = {name for _line, name in _copies(source=_HOME.read_text(encoding="utf-8"))}
    assert found == set(_TABLES), f"the home holds {sorted(found)}, expected {sorted(_TABLES)}"
