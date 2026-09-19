"""Which genre/brief keys the RESOLVERS actually read, found by an AST scan.

NOT collected (no `_test` suffix). Split out of `brief_keys_test` under M008: that module is
grandfathered at its size and must not grow, and the scan gained a fourth reader FORM when a
shared slice validator (`brief_slice.slice_name`) took over the path-component rule for every
slice-valued key.
"""
from __future__ import annotations

import ast
from pathlib import Path

from common.constants import _ROOT


READER_SOURCES: tuple[Path, ...] = (
    *sorted((_ROOT / "src" / "brief").glob("*.py")),
    *sorted((_ROOT / "src" / "composition_model").glob("*.py")),
    _ROOT / "src" / "driver.py",
    _ROOT / "src" / "driver_scoring.py",
)
DICT_NAMES: frozenset[str] = frozenset({"merged", "brief", "brief_dict", "pf", "genre_file"})
# Read only to be refused by NAME (the retired Form-axis field): read, and never legal.
READ_TO_REFUSE: frozenset[str] = frozenset({"composition_model"})
# Legal, but invisible to a literal scan: CanonEngineModel.journey_labels reads
# `"development_journey_" + mode_key`.
READ_BY_CONCATENATION: frozenset[str] = frozenset({
    "development_journey_major", "development_journey_minor",
})


def _string_key(node: ast.AST) -> set[str]:
    """The key when `node` is a string literal, else nothing."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    return set()


def _names_a_dict(node: ast.AST) -> bool:
    return isinstance(node, ast.Name) and node.id in DICT_NAMES


def _keyword(node: ast.Call, name: str) -> ast.AST | None:
    return next((kw.value for kw in node.keywords if kw.arg == name), None)


def _key_read_by(node: ast.AST) -> set[str]:
    """The literal key `node` reads off a genre/brief dict.

    Four forms: `d["k"]`, `d.get("k", ...)`, `"k" in d`, and a keyword reader
    `f(merged=d, key="k")` -- the shape a shared VALIDATOR takes (`brief_slice.slice_name`, which
    refuses a slice name that is not one safe path component, for every slice-valued key)."""
    if isinstance(node, ast.Call) and node.keywords:
        holder = _keyword(node, "merged") or _keyword(node, "brief")
        key = _keyword(node, "key")
        if holder is not None and key is not None and _names_a_dict(holder):
            return _string_key(key)
    if isinstance(node, ast.Subscript) and _names_a_dict(node.value):
        return _string_key(node.slice)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get" and _names_a_dict(node.func.value) and node.args):
        return _string_key(node.args[0])
    if (isinstance(node, ast.Compare) and len(node.ops) == 1
            and isinstance(node.ops[0], (ast.In, ast.NotIn)) and _names_a_dict(node.comparators[0])):
        return _string_key(node.left)
    return set()


def literal_keys_read(source: str) -> set[str]:
    return {key for node in ast.walk(ast.parse(source)) for key in _key_read_by(node)}


def keys_read_by_the_readers() -> set[str]:
    return {
        key for path in READER_SOURCES
        for key in literal_keys_read(path.read_text(encoding="utf-8"))
    }


