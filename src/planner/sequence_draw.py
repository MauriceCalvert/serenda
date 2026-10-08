"""The sequence section's per-piece draw (docs/Tier3_Design/toccata.md S6q.2): which of Bach's sequence sections the
body takes its model and path from, decided once from the seed (A005).

One `sequence` row, taken WHOLE, from the rows of the piece's own metre only (S6d.2's F1), on its own salt. An empty
pool is refused naming the metre and the file, never filled from another metre.
"""
from __future__ import annotations

import random
from functools import lru_cache
from pathlib import Path

from common.domain_sequence import SequenceRow
from planner.opening_witnesses import opening_witnesses_path
from planner.sequence_witnesses import SequenceWitnesses, load_sequence_witnesses

_SEQUENCE_SALT: int = 0x5E0E      # the sequence's stream (separate from every other plan draw)


@lru_cache(maxsize=None)
def _witnesses(path: Path) -> SequenceWitnesses:
    return load_sequence_witnesses(path)


def draw_sequence(*, named: str, genre: str, metre: tuple[int, int], seed: int) -> SequenceRow:
    """The piece's sequence row (module docstring)."""
    w: SequenceWitnesses = _witnesses(opening_witnesses_path(named=named, source=f"genre {genre!r}: plan_models"))
    pool: list[SequenceRow] = sorted((r for r in w.sequence if r.metre == metre), key=lambda r: r.work)
    assert pool, (f"{named}: no sequence row in {metre[0]}/{metre[1]}; the body draws only rows of the piece's own "
                  f"metre -- compose in a metre the witnesses were measured in")
    return random.Random(seed + _SEQUENCE_SALT).choice(pool)
