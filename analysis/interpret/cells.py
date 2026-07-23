"""Mined interval cells + TF-IDF distinctiveness (spec T5 vocabulary). Pure + deterministic.

A cell is an n-gram of consecutive directed-semitone melodic intervals within one voice
line (the Tier-1 ``mel_interval``, ordered by ``rawOffset``), segmented at each voice-line
boundary (``mel_interval`` is None). Distinctiveness is the inverse document frequency
``idf = ln(N_pieces / df)``, ``df`` = the number of distinct pieces containing the cell --
df-based ONLY (no term-frequency weighting), so a fingerprint repeated many times inside
ONE witness still scores distinctive (the guard against a grammar quoting one piece). A
cadential/scalar cliche sits in most pieces -> low idf -> ``genre-general``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

_N = 3          # cell = 3 intervals (4 notes): the df-spread sweet spot (T5 corpus study)
_GENERAL = 0.05  # a cell in >= 5% of pieces is a genre-general cliche (idf <= ln 20)


@dataclass(frozen=True)
class Occurrence:
    intervals: tuple[int, ...]
    off_lo: float
    off_hi: float


def cells(intervals: list[int | None], offsets: list[float]) -> list[Occurrence]:
    """Overlapping n-gram cells of one voice's interval stream. ``offsets`` are the
    per-note onsets (same order + length as ``intervals``); a window containing a None
    (a voice-line boundary) is skipped so no cell straddles two voices."""
    out: list[Occurrence] = []
    for i in range(len(intervals) - _N):
        window = intervals[i:i + _N]
        if any(v is None for v in window):
            continue
        out.append(Occurrence(tuple(int(v) for v in window), offsets[i], offsets[i + _N]))
    return out


def idf(df: int, n_pieces: int) -> float:
    """Inverse document frequency ``ln(N/df)`` -- 0 for a cell in every piece, max for a
    single-witness cell."""
    assert 0 < df <= n_pieces, f"df {df} out of range for {n_pieces} pieces"
    return round(math.log(n_pieces / df), 6)


def label(df: int, n_pieces: int) -> str:
    """``genre-general`` (a cliche in >= 5% of pieces) or ``distinctive`` (rarer)."""
    return "genre-general" if df >= _GENERAL * n_pieces else "distinctive"


def grain() -> int:
    return _N
