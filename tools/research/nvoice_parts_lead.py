"""LEAD, TURN and HAND-OFF over parts (`docs/Tier4_Specs/nvoice_parts_census.md` S5).

The LEAD of a bar is the principal part with the most onsets, if strictly more than every other; else
the bar is shared. This is onset density only -- a proxy for the voice the ear follows, blind to a
subject stated in long notes -- and every report says so beside it. A TURN is a run of bars with one
lead; shared bars bounded by the same lead are absorbed. A HAND-OFF is the boundary between two turns
with different leads, and it is MARKED by any of: `entry` (the incoming part rests at least a beat
before its first onset of the turn), `yield` (the outgoing part has at most one onset in the incoming
turn's first bar), `cross` (the pair is inverted within a bar either side), `echo` (the incoming part's
first `echo_intervals` melodic intervals occur, exactly, in the outgoing part's turn).

Auxiliary parts (a body's second line) are never lead candidates.
"""
from __future__ import annotations

import bisect
from dataclasses import dataclass

from nvoice_formation import CensusParams
from nvoice_parts_pairs import home_sign
from nvoice_parts_piece import PartsPiece
from nvoice_settings import EPS
from nvoice_voice_bar import Stream

MARK_ENTRY, MARK_YIELD, MARK_CROSS, MARK_ECHO = "entry", "yield", "cross", "echo"
MARKS = (MARK_ENTRY, MARK_YIELD, MARK_CROSS, MARK_ECHO)


@dataclass(frozen=True)
class Turn:
    part: int
    first_bar: int
    last_bar: int


@dataclass(frozen=True)
class HandOff:
    bar: int
    outgoing: str
    incoming: str
    marks: tuple[str, ...]


@dataclass(frozen=True)
class LeadStats:
    principal: tuple[int, ...]
    leads: tuple[int | None, ...]
    turns: tuple[Turn, ...]
    handoffs: tuple[HandOff, ...]


def _count(stream: Stream, lo: float, hi: float) -> int:
    return bisect.bisect_left(stream.onsets, hi - EPS) - bisect.bisect_left(stream.onsets, lo - EPS)


def _intervals(stream: Stream, lo: float, hi: float) -> list[int]:
    tops: dict[float, int] = {}
    for n in stream.notes:
        if lo - EPS <= n.off < hi - EPS:
            tops[n.off] = max(tops.get(n.off, -1), n.pitch)
    line = [tops[t] for t in sorted(tops)]
    return [b - a for a, b in zip(line, line[1:])]


def _entry(stream: Stream, start: float, beat: float) -> bool:
    i = bisect.bisect_left(stream.onsets, start - EPS)
    if i == len(stream.onsets):
        return False
    first = stream.onsets[i]
    before = [n.end for n in stream.notes if n.off < first - EPS]
    return not before or first - max(before) >= beat - EPS


def handoff_marks(piece: PartsPiece, x: Turn, y: Turn, p: CensusParams) -> tuple[str, ...]:
    """The marks of the hand-off from turn *x* to turn *y* (module docstring): also the ruler
    tools/research/nvoice_parts_ours.py lays on OUR plans' hand-offs."""
    start = piece.bar_start(y.first_bar)
    sx, sy = piece.streams[x.part], piece.streams[y.part]
    marks = [MARK_ENTRY] if _entry(sy, start, piece.bar_beats[y.first_bar]) else []
    marks += [MARK_YIELD] if _count(sx, start, piece.bar_start(y.first_bar + 1)) <= 1 else []
    both = [k for k, row in enumerate(piece.pitch) if row[x.part] is not None and row[y.part] is not None]
    home = home_sign(piece, x.part, y.part, both) if both else 1
    near = [k for k in both if piece.bar_start(max(0, y.first_bar - 1)) - EPS <= piece.starts[k]
            < piece.bar_start(min(piece.n_bars, y.first_bar + 1)) - EPS]
    marks += [MARK_CROSS] if any((piece.pitch[k][x.part] - piece.pitch[k][y.part]) * home < 0 for k in near) else []
    head = _intervals(sy, start, piece.bar_lines[-1])[:p.echo_intervals]
    body = _intervals(sx, piece.bar_start(x.first_bar), start)
    n = p.echo_intervals
    echoed = len(head) == n and any(body[i:i + n] == head for i in range(len(body) - n + 1))
    return tuple(marks + ([MARK_ECHO] if echoed else []))


def lead_stats(piece: PartsPiece, p: CensusParams) -> LeadStats:
    principal = tuple(i for i, part in enumerate(piece.parts) if not part.aux)
    assert len(principal) >= 2, f"{piece.label}: lead needs two principal parts, the map gives {len(principal)}"
    leads: list[int | None] = []
    for bar in range(piece.n_bars):
        lo, hi = piece.bar_start(bar), piece.bar_start(bar + 1)
        counts = sorted(((_count(piece.streams[i], lo, hi), i) for i in principal), reverse=True)
        leads.append(counts[0][1] if counts[0][0] > counts[1][0] else None)
    runs: list[Turn] = []
    for bar, lead in enumerate(leads):
        if lead is None:
            continue
        if runs and runs[-1].part == lead:
            runs[-1] = Turn(lead, runs[-1].first_bar, bar)
        else:
            runs.append(Turn(lead, bar, bar))
    handoffs = tuple(HandOff(y.first_bar, piece.parts[x.part].name, piece.parts[y.part].name, handoff_marks(piece, x, y, p))
                     for x, y in zip(runs, runs[1:]))
    return LeadStats(principal, tuple(leads), tuple(runs), handoffs)
