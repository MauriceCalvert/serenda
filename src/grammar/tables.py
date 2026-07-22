"""Vocabulary-table loader: data/grammars/ritornello/cells.yaml -> the figures' cells.

The tables are the A003 data half of the figures; each figure module binds its
module constants from `cell_row`/`cell_rows`, so the musical logic reads
unchanged. Defensive parse (assume the YAML is faulty): a bad table throws
naming the file, the table, and the fix. Row arity is the consuming figure's
contract and is validated here -- a wrong-arity table is rejected at load
(E007 fixtures in tests/ritornello_tables_test.py).
"""

from functools import cache
from pathlib import Path

import yaml

_CELLS_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "ritornello" / "cells.yaml"
)

# table name -> row arity. _ROW_ARITY tables are ONE flat integer row;
# _ROWS_ARITY tables are a list of equal-arity rows.
_ROW_ARITY: dict[str, int] = {
    "turn_bass": 8, "scaffold": 8, "axis_cell": 8, "axis_cell_2": 8,
    "z_descents": 4, "tail_run": 4, "y_bass": 8, "y_pickup": 3,
    "p_ascent": 8, "lament_cell": 16, "relaunch": 4,
    "suspension_timing": 3, "cadence_suspension": 3,
}
_ROWS_ARITY: dict[str, int] = {
    "turn_variants": 16, "spin_shapes": 8, "chain_cells": 8, "pad_walks": 4,
    "k_climbs": 4, "y_cells": 3, "returning_cells": 4, "bariolage_masks": 4,
}
_Y_SLOT_MAX: int = 15   # y_cells rows are [slot16, offset, dur16ths]
# Suspension timing rows are [prep_slot16, hold16, resolve_dur16]; a hold that
# does not span 2+ sixteenths cannot cross the accent, so the note would be
# re-struck ON the beat -- an appoggiatura, never a suspension (finding #0145).
_SUSPENSION_TIMINGS: tuple[str, ...] = ("suspension_timing", "cadence_suspension")
_SUSPENSION_HOLD_MIN: int = 2


def parse_cells(*, data: object, source: str) -> dict[str, tuple]:
    """Parse + validate the whole cells mapping (testable on raw dicts)."""
    assert isinstance(data, dict), f"{source}: top level must be a mapping"
    expected: set[str] = set(_ROW_ARITY) | set(_ROWS_ARITY)
    assert set(data) == expected, (
        f"{source}: tables {sorted(set(data) ^ expected)} unknown or missing; "
        f"the file must define exactly {sorted(expected)}"
    )
    out: dict[str, tuple] = {}
    for name, arity in _ROW_ARITY.items():
        out[name] = _row(name=name, raw=data[name], arity=arity, source=source)
    for name, arity in _ROWS_ARITY.items():
        raw: object = data[name]
        assert isinstance(raw, list) and raw, (
            f"{source}: {name} must be a non-empty list of rows"
        )
        out[name] = tuple(
            _row(name=name, raw=r, arity=arity, source=source) for r in raw
        )
    _check_special(tables=out, source=source)
    return out


def _row(*, name: str, raw: object, arity: int, source: str) -> tuple[int, ...]:
    assert isinstance(raw, list) and all(isinstance(v, int) for v in raw), (
        f"{source}: {name} rows must be flat integer lists, got {raw!r}"
    )
    assert len(raw) == arity, (
        f"{source}: {name} row {raw} has {len(raw)} slots; the consuming "
        f"figure's contract needs exactly {arity}"
    )
    return tuple(raw)


def _check_special(*, tables: dict[str, tuple], source: str) -> None:
    for slot16, _off, dur16 in tables["y_cells"]:
        assert 0 <= slot16 <= _Y_SLOT_MAX, (
            f"{source}: y_cells slot {slot16} outside [0, {_Y_SLOT_MAX}]"
        )
        assert dur16 >= 1, (
            f"{source}: y_cells duration {dur16} must be >= 1 sixteenth"
        )
    for mask in tables["bariolage_masks"]:
        assert all(v in (0, 1) for v in mask), (
            f"{source}: bariolage_masks are 0/1 selectors (0 = pedal, "
            f"1 = upper octave), got {mask}"
        )
    for name in _SUSPENSION_TIMINGS:
        _prep, hold16, _resolve = tables[name]
        assert hold16 >= _SUSPENSION_HOLD_MIN, (
            f"{source}: {name} hold {hold16} < {_SUSPENSION_HOLD_MIN} sixteenths "
            f"cannot cross the accent -- a re-struck beat is no suspension"
        )


@cache
def _tables() -> dict[str, tuple]:
    assert _CELLS_PATH.exists(), (
        f"ritornello cell tables not found: {_CELLS_PATH}"
    )
    with _CELLS_PATH.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    return parse_cells(data=data, source=_CELLS_PATH.name)


def cell_row(name: str) -> tuple[int, ...]:
    """One flat integer table (e.g. turn_bass, scaffold)."""
    assert name in _ROW_ARITY, (
        f"unknown flat cell table {name!r}; known: {sorted(_ROW_ARITY)}"
    )
    return _tables()[name]


def cell_rows(name: str) -> tuple[tuple[int, ...], ...]:
    """One list-of-rows table (e.g. turn_variants, spin_shapes)."""
    assert name in _ROWS_ARITY, (
        f"unknown cell rows table {name!r}; known: {sorted(_ROWS_ARITY)}"
    )
    return _tables()[name]
