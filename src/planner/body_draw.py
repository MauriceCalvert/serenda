"""The Adagio body's per-piece draw (docs/Tier3_Design/toccata.md S6h.2): which of Bach's chordal Adagios the body after
the opening takes its measurements from, decided once from the seed (A005).

One `adagio_body` row, taken WHOLE, from the rows of the piece's own metre only (a per-bar rate is a fact of its bar,
S6d.2's F1), on its own salt -- independent of the opening's draw: a row is the facts of its whole Adagio, and the
opening's work is one of two. An empty pool is refused naming the metre and the file, never filled from another metre.
"""
from __future__ import annotations

import random
from functools import lru_cache
from pathlib import Path

from planner.body_witnesses import BodyRow, BodyWitnesses, load_body_witnesses
from planner.cell_rows import CellRow
from planner.opening_witnesses import opening_witnesses_path

_BODY_SALT: int = 0xB0D7         # the body's stream (separate from every other plan draw)


@lru_cache(maxsize=None)
def _witnesses(path: Path) -> BodyWitnesses:
    return load_body_witnesses(path)


def draw_body(*, named: str, genre: str, metre: tuple[int, int], seed: int) -> BodyRow:
    """The piece's body row (module docstring)."""
    w: BodyWitnesses = _witnesses(opening_witnesses_path(named=named, source=f"genre {genre!r}: plan_models"))
    pool: list[BodyRow] = sorted((r for r in w.adagio_body if r.metre == metre), key=lambda r: r.work)
    assert pool, (f"{named}: no adagio_body row in {metre[0]}/{metre[1]}; the body draws only rows of the piece's own "
                  f"metre -- compose in a metre the witnesses were measured in")
    return random.Random(seed + _BODY_SALT).choice(pool)


def body_cells(*, named: str, genre: str) -> tuple[CellRow, ...]:
    """The cell vocabulary beside the rows (toccata.md S6i.3), read in 4/4 like the rows it was mined from."""
    return _witnesses(opening_witnesses_path(named=named, source=f"genre {genre!r}: plan_models")).cells


def recit_cells(*, named: str, genre: str) -> tuple[CellRow, ...]:
    """The RECIT kind's vocabulary (toccata.md S6l): 903/1's Recitativ half bars, in 4/4."""
    return _witnesses(opening_witnesses_path(named=named, source=f"genre {genre!r}: plan_models")).recit_cells


def fast_cells(*, named: str, genre: str) -> tuple[CellRow, ...]:
    """The COUNTER kind's vocabulary (toccata.md S6n): the fast sections' counterpoint half bars, in 4/4."""
    return _witnesses(opening_witnesses_path(named=named, source=f"genre {genre!r}: plan_models")).fast_cells
