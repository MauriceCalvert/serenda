"""SEGMENTS of a two-tune piece (docs/Tier3_Design/scarlatti_two_tunes.md S3): the piece cut where its rule changes,
so that each segment is rebuilt by one rule (`two_tune_rules`).

The cut covers the most notes, then uses the fewest segments. A segment holds four notes or more; two neighbours may
share their boundary note (the turn belongs to both); notes no rule covers stay between segments. Exact dynamic
programming over the piece's notes -- an analysis, not a generator.
"""
from __future__ import annotations

from collections.abc import Sequence

from analysis.style.two_tune_rules import rule_of

_MIN_SEGMENT: int = 4
Segment = tuple[int, int, str]                       # (first, last, rule), indices into the piece
_Best = tuple[int, int, tuple[Segment, ...]]         # (notes covered, -segments, the segments)


def _candidates(best: Sequence[_Best], lv: Sequence[int], roles: Sequence[str], i: int) -> list[_Best]:
    """Every way the best cover of notes 0..i-1 can end: note i-1 uncovered, or a segment ending at it."""
    out: list[_Best] = [best[i - 1]]
    for j in range(0, i - _MIN_SEGMENT + 1):
        name: str | None = rule_of(lv[j:i], roles[j:i])
        if name is None:
            continue
        fresh: _Best = best[j]
        out.append((fresh[0] + i - j, fresh[1] - 1, fresh[2] + ((j, i - 1, name),)))
        shared: _Best = best[j + 1]
        if shared[2] and shared[2][-1][1] == j:
            out.append((shared[0] + i - j - 1, shared[1] - 1, shared[2] + ((j, i - 1, name),)))
    return out


def segments(lv: Sequence[int], roles: Sequence[str]) -> tuple[Segment, ...]:
    """The piece's cover by rule segments (module docstring)."""
    assert len(lv) == len(roles), f"{len(lv)} levels but {len(roles)} roles"
    best: list[_Best] = [(0, 0, ())]
    for i in range(1, len(lv) + 1):
        best.append(max(_candidates(best, lv, roles, i), key=lambda b: (b[0], b[1])))
    return best[-1][2]
