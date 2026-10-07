"""What a support texture COSTS (docs/Tier3_Design/toccata.md S6f): the parallels the checker's own predicates find
between its parts -- D013, metric parallels, beat octaves, raw predicates read by kind, each a cost of one
(`checker.fault_cost.is_hard_kind`) -- or None where it
is unplayable: a moment the body's two hands cannot hold (`body_can_hold`, the checker's `hand_reach` reading) or a
fault of an ERROR kind. The one reading the inner parts' search and the runner over them share.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations

from checker.fault_cost import is_hard_kind
from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from playability.playability_body_reach import body_can_hold
from playability.playability_hand_reach import ReachBody

_PROBE_DEGREE: int = 1          # the predicates read pitches; a probe note's degree is never read

Line = list[tuple[Fraction, Fraction, int]]


def as_notes(lines: dict[int, Line]) -> dict[int, list[Note]]:
    return {p: [Note(pitch=m, onset=o, duration=d, voice=p, degree=_PROBE_DEGREE) for o, d, m in line]
            for p, line in lines.items()}


def support_cost(lines: dict[int, Line], *, body: ReachBody, metre: tuple[int, int],
                 since: Fraction | None = None, against: int | None = None, held_with: Line = ()) -> int | None:
    """The faults *lines* carry at or after *since* -- only between *against* and the others, when given -- as a cost;
    None where an onset at or after *since* cannot be held by *body*'s hands together with *held_with* (notes that will
    sound there, read for reach only: the runner's floor, S6f.1), or a fault is an ERROR kind."""
    notes = as_notes(lines)
    faults = []
    for a, b in combinations(sorted(notes), 2):
        if against is not None and against not in (a, b):
            continue
        faults += [f for f in (find_pair_parallels(notes[a], notes[b], va=a, vb=b)
                               + find_pair_beat_octaves(notes[a], notes[b], metre=metre, va=a, vb=b)
                               + find_pair_metric_parallels(notes[a], notes[b], metre=metre, va=a, vb=b))
                   if since is None or f.onset >= since]
    sounding: list[Line] = [*lines.values(), list(held_with)]
    onsets = sorted({o for line in sounding for o, _d, _m in line if since is None or o >= since})
    held: bool = all(body_can_hold(tuple(sorted(m for line in sounding for o, d, m in line if o <= t < o + d)),
                                   body.reach) for t in onsets)
    if not held or any(is_hard_kind(f.kind) for f in faults):
        return None
    return len(faults)
