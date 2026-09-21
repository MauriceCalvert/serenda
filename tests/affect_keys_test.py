"""The affect files are a closed key set (#0397, extending #0380's ruling to the affects).

`brief_resolver_affect.load_affect_data` is the one read every affect reader goes through -- the brief
resolver's parse and `driver_scoring.resolve_tension_curve` -- and it refuses a key no reader reads,
naming the file, the key and the legal set (L021). Before it, a misspelt `contuor:` silently resolved
to the default `mixed`.

The nested `interval_vocabulary:` block had its own closed set here too. It went with the block on the
operator's 2026-09-21 ruling (#0440), which retired `contour`, `notes_per_bar`,
`sequenceability_weight` and `interval_vocabulary` from the affect files and the brief because no
planner, realizer or checker read any of them. `contuor` below is now simply an undeclared key --
still refused, and still the historical repro -- so a misspelling of a LIVE key (`mods` for `mode`)
is parametrised beside it.

A LIMIT of this file, stated so the next reader does not over-trust it: the scan proves a legal key
is READ BY THE PARSER, not that anything downstream acts on it. All four retired keys passed it for
months. "Read by the parser" is not "steers a note".

Rejects per E007: a misspelt top-level key, a file that is not a mapping, and the same misspelling
through the tension-curve reader. Control: every shipped affect file loads through both readers. The
allowlist is proven against its readers' own source in both directions, and that scan ships the
fixture it must reject.
"""
from __future__ import annotations

import ast
from pathlib import Path
from typing import Callable

import pytest
import yaml

import driver_scoring
from brief.brief_resolver_affect import AFFECT_KEYS, resolve_affect
from common.constants import _ROOT
from driver_scoring import resolve_tension_curve

_AFFECTS: Path = _ROOT / "data" / "rhetoric" / "affects"
_AFFECT_READER: Path = _ROOT / "src" / "brief" / "brief_resolver_affect.py"
# Each function that reads a KEY off an affect mapping: (module, function, the name it holds the
# mapping under). `load_affect_data` is NOT among them -- it is the gate that refuses an
# undeclared key, and it stopped reading any key itself when the `interval_vocabulary:` block
# it used to fetch was retired (#0440). A reader that reads nothing is refused by `_keys_read_by`,
# so adding it back would fail loudly rather than weaken the scan.
_TOP_LEVEL_READERS: tuple[tuple[Path, str, str], ...] = (
    (_AFFECT_READER, "_parse_affect", "affect_data"),
    (_ROOT / "src" / "driver_scoring.py", "resolve_tension_curve", "data"),
)
# Legal, but read by no production reader: the lab's toolbar keys its affect menu off it.
_READ_ONLY_BY_THE_LAB: frozenset[str] = frozenset({"name"})


def _string_key(node: ast.AST) -> set[str]:
    """The key when `node` is a string literal, else nothing."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    return set()


def _names(node: ast.AST, holder: str) -> bool:
    return isinstance(node, ast.Name) and node.id == holder


def _key_read(node: ast.AST, holder: str) -> set[str]:
    """The literal key `node` reads off the mapping named `holder`: `d["k"]`, `d.get("k")`, `"k" in d`."""
    if isinstance(node, ast.Subscript) and _names(node.value, holder):
        return _string_key(node.slice)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
            and _names(node.func.value, holder) and node.args):
        return _string_key(node.args[0])
    if (isinstance(node, ast.Compare) and len(node.ops) == 1
            and isinstance(node.ops[0], (ast.In, ast.NotIn)) and _names(node.comparators[0], holder)):
        return _string_key(node.left)
    return set()


def _keys_read_in(*, tree: ast.AST, holder: str) -> set[str]:
    return {key for node in ast.walk(tree) for key in _key_read(node, holder)}


def _keys_read_by(reader: tuple[Path, str, str]) -> set[str]:
    """The literal keys one reader function reads off its affect mapping."""
    path, function, holder = reader
    tree: ast.AST = ast.parse(path.read_text(encoding="utf-8"))
    found: list[ast.FunctionDef] = [
        node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == function
    ]
    assert len(found) == 1, f"{path.name} defines {len(found)} functions named {function!r}; expected one"
    keys: set[str] = _keys_read_in(tree=found[0], holder=holder)
    assert keys, f"{path.name}:{function} reads no key off `{holder}` -- the scan is reading the wrong name"
    return keys


def _affect_copy(*, directory: Path, mutate: Callable[[dict], None]) -> str:
    """A shipped affect file copied into `directory` after `mutate` edits its mapping; returns its stem."""
    source: Path = sorted(_AFFECTS.glob("*.yaml"))[0]
    data: dict = yaml.safe_load(source.read_text(encoding="utf-8"))
    mutate(data)
    (directory / source.name).write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return source.stem


def check_every_shipped_affect_file_loads_through_both_readers() -> None:
    """CONTROL: the refusal must not over-reach -- every shipped affect parses, validates and yields its
    tension curve."""
    paths: list[Path] = sorted(_AFFECTS.glob("*.yaml"))
    assert paths, f"no affect files under {_AFFECTS} -- the control compares nothing"
    for path in paths:
        resolve_affect(affects_dir=_AFFECTS, affect_name=path.stem)
        resolve_tension_curve(brief_dict={}, affect=path.stem)


@pytest.mark.parametrize("typo,value", [
    ("contuor", "arch"),
    ("mods", "major"),
], ids=["the-0397-repro", "a-live-key-misspelt"])
def check_a_misspelt_top_level_affect_key_is_refused(tmp_path: Path, typo: str, value: str) -> None:
    """REJECT (the #0397 repro, plus its live twin): `contuor: arch` used to ride through while
    `contour` took its default. `contour` is retired (#0440), so `mods` for `mode` carries the repro
    on a key that still steers something."""
    stem: str = _affect_copy(directory=tmp_path, mutate=lambda data: data.update({typo: value}))
    with pytest.raises(AssertionError) as excinfo:
        resolve_affect(affects_dir=tmp_path, affect_name=stem)
    message: str = str(excinfo.value)
    assert f"affect file {stem}.yaml sets undeclared key(s) ['{typo}']" in message, message
    assert "'mode'" in message and "'default_tension_curve'" in message, message


def check_an_affect_file_that_is_not_a_mapping_is_refused(tmp_path: Path) -> None:
    """REJECT: a YAML list is not an affect file."""
    (tmp_path / "listed.yaml").write_text("- mode\n- key_set\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="must be a YAML mapping of affect keys"):
        resolve_affect(affects_dir=tmp_path, affect_name="listed")


def check_a_retired_affect_key_is_refused(tmp_path: Path) -> None:
    """REJECT (the #0440 fixture): the four retired keys are not merely ignored, they are REFUSED --
    an affect file that still carries one names it at load rather than pretending it steers a note."""
    stem: str = _affect_copy(
        directory=tmp_path,
        mutate=lambda data: data.update(
            contour="arch", notes_per_bar=[4, 7], sequenceability_weight=0.9,
            interval_vocabulary={"step_bias": 0.7},
        ),
    )
    with pytest.raises(AssertionError) as excinfo:
        resolve_affect(affects_dir=tmp_path, affect_name=stem)
    message: str = str(excinfo.value)
    for retired in ("contour", "interval_vocabulary", "notes_per_bar", "sequenceability_weight"):
        assert f"'{retired}'" in message, (retired, message)


def check_the_tension_curve_reader_refuses_an_undeclared_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """REJECT: the second affect reader goes through the same validated read, so it refuses too."""
    stem: str = _affect_copy(directory=tmp_path, mutate=lambda data: data.update(contuor="arch"))
    monkeypatch.setattr(driver_scoring, "AFFECTS_DIR", tmp_path)
    with pytest.raises(AssertionError, match=r"undeclared key\(s\) \['contuor'\]"):
        resolve_tension_curve(brief_dict={}, affect=stem)


def check_every_key_an_affect_reader_reads_is_legal() -> None:
    """The allowlist covers its readers: no reader reads a key the load would refuse."""
    top: set[str] = set().union(*(_keys_read_by(reader) for reader in _TOP_LEVEL_READERS))
    assert top <= AFFECT_KEYS, (
        f"affect readers read {sorted(top - AFFECT_KEYS)}, which AFFECT_KEYS does not declare -- add each "
        f"to its reader's set in src/brief/brief_resolver_affect.py"
    )


def check_every_legal_affect_key_has_a_reader() -> None:
    """The allowlist keeps nothing its readers dropped: every legal key is read, save `name`, which only
    the lab reads. `key_character`, read by nothing at all, was removed (#0397); `contour`,
    `notes_per_bar`, `sequenceability_weight` and `interval_vocabulary`, read only by the parser that
    declared them legal, were removed (#0440)."""
    top: set[str] = set().union(*(_keys_read_by(reader) for reader in _TOP_LEVEL_READERS))
    assert set(AFFECT_KEYS) - top == _READ_ONLY_BY_THE_LAB, (
        f"legal but read by no production reader: {sorted(set(AFFECT_KEYS) - top)}; expected exactly "
        f"{sorted(_READ_ONLY_BY_THE_LAB)} -- retire the key from the affect files and the allowlist, "
        f"or wire it"
    )


def check_the_reader_scan_catches_an_undeclared_read() -> None:
    """REJECT (the scan's own fixture, E007): a read by `.get`, by subscript and by membership is reported,
    and a read off another name is not -- a scan that never reports proves nothing."""
    source: str = (
        "def reader(affect_data, other):\n"
        "    first = affect_data.get('typo_key')\n"
        "    second = affect_data['other_typo']\n"
        "    third = other['not_the_affect']\n"
        "    return 'third_typo' in affect_data\n"
    )
    reported: set[str] = _keys_read_in(tree=ast.parse(source), holder="affect_data") - AFFECT_KEYS
    assert reported == {"typo_key", "other_typo", "third_typo"}, reported
