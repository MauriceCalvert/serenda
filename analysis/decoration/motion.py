"""Voice-leading motion between successive verticals (spec S1 motion layer).

For each voice pair, classify the motion between consecutive sounding frames
(parallel / contrary / oblique / similar) and flag the two perfect-consonance faults:
``parallel_perfect`` (parallel motion into the same perfect interval -- parallel 5ths
/ 8ves) and ``hidden`` (similar motion into a perfect interval by leap). Tracked by
voice LABEL (not hi/lo) so a voice crossing does not masquerade as contrary motion.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from analysis.decoration.music import consonance
from analysis.decoration.rows import NoteRow
from analysis.decoration.slices import frames
from analysis.decoration.verticals import _voice_top

_PERFECT_IC = frozenset({0, 7})     # unison/octave (0) and fifth (7), mod 12


@dataclass(frozen=True)
class Motion:
    offset: float
    voice_pair: str
    motion: str
    into_perfect: int
    parallel_perfect: int
    hidden: int


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _classify(da: int, db: int) -> str:
    if da == 0 and db == 0:
        return "static"
    if da == 0 or db == 0:
        return "oblique"
    if da == db:
        return "similar"
    return "contrary"


def motion(notes: list[NoteRow]) -> list[Motion]:
    """Motion events for every voice pair across successive frames."""
    seq = [(t, _voice_top(s)) for t, s in frames(notes)]
    voices = sorted({v for _, top in seq for v in top})
    out: list[Motion] = []
    for va, vb in combinations(voices, 2):
        pts = [(t, top[va], top[vb]) for t, top in seq if va in top and vb in top]
        for (_, a1, b1), (t2, a2, b2) in zip(pts, pts[1:]):
            kind = _classify(_sign(a2 - a1), _sign(b2 - b1))
            if kind == "static":
                continue
            arr_perf = abs(a2 - b2) % 12 in _PERFECT_IC
            parallel = kind == "similar" and (a2 - b2) == (a1 - b1)
            par_perf = parallel and arr_perf and (abs(a1 - b1) % 12 in _PERFECT_IC)
            hidden = kind == "similar" and arr_perf and not par_perf
            out.append(Motion(offset=round(t2, 6), voice_pair=f"{va}-{vb}", motion=kind,
                              into_perfect=int(arr_perf), parallel_perfect=int(par_perf),
                              hidden=int(hidden)))
    return out
