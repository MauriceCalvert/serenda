"""Two-tune TOPICS -- the second half of the detector: which zigzag runs the ear hears as two tunes
(docs/Tier3_Design/scarlatti_two_tunes.md S2.1 (5)-(8), the operator's rulings of 2026-10-11).

1. A run is split at every onset that strikes two or more notes: A and B struck together is no alternation. The
   pieces of three notes or more go on.
2. A piece whose beat note reaches its partner by a 2nd (the median over its pairs) is a disguised trill -- a scale
   with neighbours -- and is dropped. A pair starts on the grid of two notes' length.
3. A piece's SPACING is its median neighbour gap in scale steps (a 3rd = 2), rounded up.
4. A piece joins the topic of the piece before when it restates it: it starts within two bars of that piece's end and
   has its step shape (each step the same direction, within one step), the last step ignored (it often reaches into
   the next figure) or with one run starting a note later.
5. A topic QUALIFIES when it holds enough notes for its spacing (`common.two_tune_separation.min_notes`).

Pure: over one staff's onsets and the runs `two_tune_runs.zigzag_runs` found in them.
"""
from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass

from analysis.pattern.pattern_points import Onset
from common.two_tune_separation import min_notes

_RESTATE_BARS: int = 2
_MIN_PIECE: int = 3


@dataclass(frozen=True)
class Piece:
    """A stretch of a run whose every note sounds alone: its onsets, spacing (scale steps) and step shape."""
    notes: tuple[Onset, ...]
    spacing: int
    shape: tuple[int, ...]


@dataclass(frozen=True)
class Topic:
    """A piece and its immediate restatements, and whether it holds enough notes for its spacing."""
    pieces: tuple[Piece, ...]
    notes: int
    spacing: int
    qualifies: bool


def _piece(notes: Sequence[Onset]) -> Piece | None:
    lv: list[int] = [o.level for o in notes]
    gaps: list[int] = [abs(b - a) for a, b in zip(lv, lv[1:])]
    pace: int = statistics.mode(b.tick - a.tick for a, b in zip(notes, notes[1:]))
    on_beat: list[int] = [g for g, o in zip(gaps, notes) if o.tick % (2 * pace) == 0]
    if statistics.median(on_beat or gaps) <= 1:
        return None                                  # the beat note's partner a 2nd away: a disguised trill
    return Piece(notes=tuple(notes), spacing=math.ceil(statistics.median(gaps)),
                 shape=tuple(b - a for a, b in zip(lv, lv[1:])))


def pieces(line: Sequence[Onset], runs: Sequence[tuple[int, int]]) -> tuple[Piece, ...]:
    """Each run split at its struck-together onsets; the pieces of three or more notes that are not trills."""
    out: list[Piece] = []
    for lo, hi in runs:
        chunk: list[Onset] = []
        for o in [*line[lo:hi + 1], None]:
            if o is not None and not o.chord:
                chunk.append(o)
                continue
            made = _piece(chunk) if len(chunk) >= _MIN_PIECE else None
            out += [made] if made else []
            chunk = []
    return tuple(out)


def _same(a: Sequence[int], b: Sequence[int]) -> bool:
    m: int = min(len(a), len(b))
    return abs(len(a) - len(b)) <= 1 and all((x > 0) == (y > 0) and abs(x - y) <= 1 for x, y in zip(a[:m], b[:m]))


def alignment(p: Piece, q: Piece, *, bar_ticks: int) -> tuple[int, int] | None:
    """Where *q* restates *p* (module docstring, 4): the indices of its two corresponding notes -- (0, 0), or (1, 0) /
    (0, 1) where one run starts a note later, so the pair is always the SAME tune's note -- or None; the up-down
    triples compare whole."""
    if q.notes[0].tick - p.notes[-1].tick > _RESTATE_BARS * bar_ticks:
        return None
    if len(p.shape) <= 2 and len(q.shape) <= 2:
        return (0, 0) if len(p.shape) == len(q.shape) and _same(p.shape, q.shape) else None
    a, b = p.shape[:-1], q.shape[:-1]
    for at, (x, y) in (((0, 0), (a, b)), ((1, 0), (a[1:], b)), ((0, 1), (a, b[1:]))):
        if min(len(x), len(y)) >= 2 and _same(x, y):
            return at
    return None


def restates(p: Piece, q: Piece, *, bar_ticks: int) -> bool:
    """Whether *q* restates *p* (module docstring, 4)."""
    return alignment(p, q, bar_ticks=bar_ticks) is not None


def topics(found: Sequence[Piece], *, bar_ticks: int) -> tuple[Topic, ...]:
    """The pieces (in tick order) chained into topics by restatement, each judged by its length."""
    chains: list[list[Piece]] = []
    for q in found:
        if chains and restates(chains[-1][-1], q, bar_ticks=bar_ticks):
            chains[-1].append(q)
            continue
        chains.append([q])
    out: list[Topic] = []
    for c in chains:
        n: int = sum(len(p.notes) for p in c)
        sp: int = round(statistics.median(p.spacing for p in c))
        out.append(Topic(pieces=tuple(c), notes=n, spacing=sp, qualifies=n >= min_notes(sp)))
    return tuple(out)
