"""What a support texture COSTS (docs/Tier3_Design/toccata.md S6f): the parallels the checker's own predicates find
between its parts -- D013, metric parallels, beat octaves, raw predicates read by kind, each a cost of one
(`checker.fault_cost.is_hard_kind`) -- or None where it
is unplayable: a moment the body's two hands cannot hold (`body_can_hold`, the checker's `hand_reach` reading) or a
fault of an ERROR kind, the struck second neither voice resolves among them (`unresolved_struck_second`, S6s.9: run
here since that stage, judged only where the lines given decide it). The one reading the inner parts' search, the
runner over them and the chordal body's search share.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations

from checker.fault_cost import is_hard_kind
from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from checker.piece_checker_parallels import find_pair_parallels
from checker.piece_checker_struck_second import unresolved_struck_second
from common.domain import Note
from playability.playability_body_reach import body_can_hold
from playability.playability_hand_reach import ReachBody

_PROBE_DEGREE: int = 1          # the predicates read pitches; a probe note's degree is never read

Line = list[tuple[Fraction, Fraction, int]]


def as_notes(lines: dict[int, Line]) -> dict[int, list[Note]]:
    return {p: [Note(pitch=m, onset=o, duration=d, voice=p, degree=_PROBE_DEGREE) for o, d, m in line]
            for p, line in lines.items()}


def support_cost(lines: dict[int, Line], *, body: ReachBody | None, metre: tuple[int, int],
                 since: Fraction | None = None, against: int | None = None, held_with: Line = (),
                 why: list[str] | None = None) -> int | None:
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
    # The struck second neither voice resolves (an ERROR kind, toccata.md S6s.9): judged once DECIDED by the lines given,
    # so a note at the search's frontier is never misread as unresolved.
    faults += [f for f in unresolved_struck_second([n for line in notes.values() for n in line],
                                                   decided_from=since if since is not None else Fraction(0))
               if against is None or against in f.voices]
    sounding: list[Line] = [*lines.values(), list(held_with)]
    onsets = sorted({o for line in sounding for o, _d, _m in line if since is None or o >= since})
    chords = (tuple(sorted(m for line in sounding for o, d, m in line if o <= t < o + d)) for t in onsets)
    unheld: tuple[int, ...] | None = next((c for c in chords if not body_can_hold(c, body.reach)), None) if body is not None else None
    held: bool = unheld is None
    hard = [f.kind for f in faults if is_hard_kind(f.kind)]
    if why is not None and unheld is not None:
        why.append(f"hands {len(unheld)} notes over {unheld[-1] - unheld[0]}")
    elif why is not None and hard:
        why.append(str(hard[0]))
    if not held or hard:
        return None
    return len(faults)
