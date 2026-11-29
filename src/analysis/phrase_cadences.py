"""Where an expert-annotated binary movement CLOSES inside each half (scarlatti_phrase_design.md S2.1, P1).

Reads the experts' cadence marks (`tScoreMark` kind `cadence`: PAC / IAC / HC / DC / EC, each with its local key) and
the repeat map (`tScoreMeasure`): halves split at the double bar (`analysis.binary_journey._double_bar_tick`), each
cadence placed at its bar counted from the half's start. Given facts, transcribed (dcml_programme.md S7). The reading
(`halves_of`) serves the study report (`tools/research/scarlatti_phrase_cadences.py`) and the miner (`tools/research/mine_binary_phrases.py`,
`phrase_table`), one authority (L017).
"""
from __future__ import annotations

import bisect
import sqlite3
from collections import Counter
from dataclasses import dataclass

from analysis.binary_journey import _double_bar_tick

_MEASURES: str = ("SELECT mc, at_tick, next FROM tScoreMeasure WHERE movement = ? AND part = "
                  "(SELECT min(part) FROM tScoreMeasure WHERE movement = ?) ORDER BY mc")
_CADENCES: str = ("SELECT at_tick, value, key_pc, key_minor FROM tScoreMark WHERE movement = ? AND kind = 'cadence' "
                  "ORDER BY at_tick, seq")
THIRDS: tuple[str, ...] = ("first", "middle", "last")
# The interior close types the phrase plan draws: the experts' half, perfect, imperfect and deceptive closes. The
# evaded close (EC, 3% of interiors) is not among them: the cadence family declares no evaded gesture.
INTERIOR_TYPES: tuple[str, ...] = ("HC", "PAC", "IAC", "DC")


@dataclass(frozen=True)
class Close:
    """One expert cadence: its bar from the half's start (1-based), its type, and its key against the piece's home
    tonic and the first half's closing key (`home` / `medial` / `other`)."""
    bar: int
    kind: str
    key: str


@dataclass(frozen=True)
class Half:
    """One half of a movement: its length in bars and its cadences in bar order (the last is the half's own close)."""
    index: int
    bars: int
    closes: tuple[Close, ...]


def halves_of(*, conn: sqlite3.Connection, movement: int) -> tuple[Half, ...]:
    """The movement's halves, or () when it has no double bar or no cadence mark."""
    measures = [(int(m), int(t), n) for m, t, n in conn.execute(_MEASURES, (movement, movement))]
    split: int | None = _double_bar_tick(measures)
    cads = conn.execute(_CADENCES, (movement,)).fetchall()
    if split is None or not cads:
        return ()
    starts: list[int] = sorted({t for _m, t, _n in measures})
    home = (cads[-1][2], cads[-1][3])
    first = [c for c in cads if c[0] < split]
    medial = (first[-1][2], first[-1][3]) if first else None
    out: list[Half] = []
    for index, (lo, hi) in enumerate(((0, split), (split, None))):
        cs = [c for c in cads if c[0] >= lo and (hi is None or c[0] < hi)]
        b0: int = bisect.bisect_right(starts, lo)
        b1: int = bisect.bisect_right(starts, hi) - 1 if hi is not None else len(starts)
        if not cs or b1 <= b0:
            continue
        out.append(Half(index=index, bars=b1 - b0 + 1, closes=tuple(
            Close(bar=bisect.bisect_right(starts, t) - b0 + 1, kind=str(v),
                  key="home" if (pc, mi) == home else "medial" if (pc, mi) == medial else "other")
            for t, v, pc, mi in cs)))
    return tuple(out)


def third_of(*, bar: int, half_bars: int) -> int:
    """Which third of a half of *half_bars* bars its *bar* (1-based) lies in: 0, 1 or 2."""
    return min(2, 3 * (bar - 1) // half_bars)


def gaps(halves: list[Half]) -> list[int]:
    """The bars between successive cadences of every half, the half's start counting as the first boundary."""
    return [c.bar - a for h in halves for a, c in zip((0, *(x.bar for x in h.closes)), h.closes)]


def phrase_table(halves: list[Half]) -> dict[str, object]:
    """The table `planner.binary_phrases_load` reads: the gap sample (ascending) and, per third of the half, how many
    INTERIOR closes (every cadence but the half's own last) were of each drawn type (`INTERIOR_TYPES`)."""
    interior: dict[str, Counter] = {t: Counter() for t in THIRDS}
    for h in halves:
        for c in h.closes[:-1]:
            interior[THIRDS[third_of(bar=c.bar, half_bars=h.bars)]][c.kind] += 1
    return {"population": len(halves), "gaps": sorted(gaps(halves)),
            "interior": {t: {k: interior[t][k] for k in INTERIOR_TYPES} for t in THIRDS}}
