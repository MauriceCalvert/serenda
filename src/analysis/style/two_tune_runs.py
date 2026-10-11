"""ZIGZAG RUNS in one staff's line -- the first half of the two-tune detector (docs/Tier3_Design/scarlatti_two_tunes.md
S2.1 (1)-(3), the operator's definition of 2026-10-11).

A run is a stretch of the line (one pitch per onset: `Onset.line`, the upper staff's top, the lower staff's bottom)
whose notes are evenly spaced, an eighth apart or closer, and whose direction flips on every note. Its even and odd
notes are two tunes: each new note stays on its tune's side of the note before (no crossing), the two tunes move the
same way (a turn is tolerated -- one tune may turn a note before the other, never two notes running), and they may
not BOTH stand still (a trill). A run may open on one note twice as long as the rest. It needs four notes, three when
it moves in eighths (the up-down triples).

Pure: indices into the given line; `two_tune_topics` cuts the runs into what the ear hears as two tunes.
"""
from __future__ import annotations

from collections.abc import Sequence

from analysis.pattern.pattern_points import Onset

WHOLE: int = 5760                                    # ticks per whole note (ppq 1440)
_EIGHTH: int = WHOLE // 8                            # the slowest pace a zigzag moves at
_OPENER: int = 2                                     # a run may open on a note this many times the pace
_MIN_NOTES: int = 4
_MIN_NOTES_EIGHTHS: int = 3                          # the up-down triple


def _against(p: Sequence[int], k: int) -> bool:
    """Whether the tune of note k+1 moved against the other tune's last move."""
    m1, m2 = p[k + 1] - p[k - 1], p[k] - p[k - 2]
    return m1 != 0 and m2 != 0 and (m1 > 0) != (m2 > 0)


def _extends(p: Sequence[int], ev: Sequence[int], i: int, *, opener: bool) -> bool:
    """Whether note i+1 extends the zigzag that notes i-1 and i began."""
    a, b = p[i] - p[i - 1], p[i + 1] - p[i]
    even: bool = ev[i] == ev[i - 1] or (opener and ev[i - 1] == _OPENER * ev[i])
    if not (even and ev[i] <= _EIGHTH and a != 0 and b != 0 and (a > 0) != (b > 0)):
        return False
    if i >= 2 and p[i + 1] == p[i - 1] and p[i] == p[i - 2]:
        return False                                 # neither tune moves: a trill
    if i >= 2 and ((p[i + 1] > p[i]) != (p[i - 1] > p[i]) or (p[i + 1] > p[i]) != (p[i - 1] > p[i - 2])):
        return False                                 # the tunes cross
    return i < 3 or not (_against(p, i) and _against(p, i - 1))


def zigzag_runs(line: Sequence[Onset]) -> tuple[tuple[int, int], ...]:
    """Every zigzag run of *line* (one staff's onsets in tick order) as (first, last) indices, in order."""
    p: list[int] = [o.line for o in line]
    ev: list[int] = [b.tick - a.tick for a, b in zip(line, line[1:])]
    out: list[tuple[int, int]] = []
    i: int = 1
    while i < len(ev):
        if not _extends(p, ev, i, opener=True):
            i += 1
            continue
        j: int = i
        while j + 1 < len(ev) and _extends(p, ev, j + 1, opener=False):
            j += 1
        need: int = _MIN_NOTES_EIGHTHS if ev[i] >= _EIGHTH else _MIN_NOTES
        if j - i + 3 >= need:
            out.append((i - 1, j + 1))
        i = j + 1
    return tuple(out)
