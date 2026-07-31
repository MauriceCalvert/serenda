"""Mined interval cells + TF-IDF distinctiveness (Tier 2, T5 vocabulary). Pure, deterministic.

Ported from the retired `analysis/interpret/cells.py`. Two changes, both forced by the corpus:

  * a cell is an n-gram of consecutive melodic intervals within one STREAM (the given
    `(track, channel)` read unit), not within a voice line -- the voice surface was excised
    (SPEC section 4a);
  * `df` counts MOVEMENTS, not pieces. The unit changed, so the name had to: the corpus holds
    1,226 canonical movements, and calling them pieces is how a stale reader convinces itself
    the ids are the old ones.

A window containing a None interval is skipped, which is what keeps a cell inside one line:
None means "this note ends its stream". A window containing a DOUBTFUL interval is skipped
too, and that is the new half -- see `interpret_read.MEL_POLICY`. Distinctiveness is the
inverse document frequency ``idf = ln(N / df)``, df-based ONLY (no term-frequency weighting),
so a fingerprint repeated many times inside ONE witness still scores distinctive (the guard
against a grammar quoting one movement). A cadential/scalar cliche sits in most movements ->
low idf -> ``genre-general``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

_N = 3          # cell = 3 intervals (4 notes): the df-spread sweet spot (T5 corpus study)
_GENERAL = 0.05  # a cell in >= 5% of movements is a genre-general cliche (idf <= ln 20)


@dataclass(frozen=True)
class Occurrence:
    intervals: tuple[int, ...]
    off_lo: float
    off_hi: float


def cells(intervals: list[int | None], offsets: list[float],
          doubts: list[int]) -> list[Occurrence]:
    """Overlapping n-gram cells of one stream's interval sequence.

    `offsets` and `doubts` are the per-note onsets and `mel_doubt` flags, in the same order
    and of the same length as `intervals`. A window is skipped when it contains

      * a None interval -- the stream ends there, so a cell across it would join two lines; or
      * a DOUBTFUL interval -- the "successor" is a chord partner or an overlapped second line,
        so the interval is not melodic and a cell built on it is not a melodic cell.

    The doubt is dropped at WINDOW granularity rather than treated as a line end, which is the
    whole reason Tier 2 reads the flagged policy: withholding the interval instead would end
    the line at every chord and shred a keyboard stream into fragments.
    """
    assert len(offsets) == len(intervals) and len(doubts) == len(intervals), (
        f"cells() needs one offset and one doubt flag per interval, got "
        f"{len(intervals)} intervals, {len(offsets)} offsets, {len(doubts)} doubts")
    out: list[Occurrence] = []
    for i in range(len(intervals) - _N):
        window = intervals[i:i + _N]
        if any(v is None for v in window) or any(doubts[i:i + _N]):
            continue
        out.append(Occurrence(tuple(int(v) for v in window), offsets[i], offsets[i + _N]))
    return out


def idf(df: int, n_movements: int) -> float:
    """Inverse document frequency ``ln(N/df)`` -- 0 for a cell in every movement, max for a
    single-witness cell."""
    assert 0 < df <= n_movements, f"df {df} out of range for {n_movements} movements"
    return round(math.log(n_movements / df), 6)


def label(df: int, n_movements: int) -> str:
    """``genre-general`` (a cliche in >= 5% of movements) or ``distinctive`` (rarer)."""
    return "genre-general" if df >= _GENERAL * n_movements else "distinctive"


def grain() -> int:
    return _N
