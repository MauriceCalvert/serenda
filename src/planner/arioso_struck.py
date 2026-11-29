"""The ARIOSO's STRUCK ARRIVALS (docs/Tier3_Design/toccata/toccata_implement.md S4f item 5; the operator, 2026-10-08:
*"i hear no struck chords"*). Inside his ariosos Bach strikes 3-4 notes; what he strikes THICK, 5-6 notes, is where a
section begins or a run lands (913/3 b1, 911/1 b30, 913/1 b8, 915/1 b5; `tools/research/toccata_arioso_study.py`), the bass
struck in octaves (913/1 b9-11 `D3+D2`).

So at each ARRIVAL -- the arioso's first strike, where the opening's runner lands, and each key area's first strike --
the bass part strikes its note doubled an OCTAVE BELOW, for as long as the bass holds it: two notes at one onset in one
part, as the struck support's members are. A double is written only where it lies inside the bass hand's compass and
every hand-spanned body can hold it with whatever sounds while it does (`body_can_hold`; playability is the hard
floor); elsewhere the arrival is struck as planned, and the reason is traced.

A pure function of the plan (A005): no search sees it, since it adds one note under the bass for one strike and moves
no line. The double is an UNMARKED member (no `Note.grip`; G3d design S1.3), so the line rule (`theory.voice_line`)
reads the group's LOWEST member -- the octave-below double -- as the bass part's line at that strike: the parallel
kinds compare pitch classes, which the octave does not change (toccata_implement.md S4f item 5). The planned bass
above it is the group's other member, which the checker's SONORITY kinds read (G3d S4.3: crossing and unison on the
hand envelope, range, warrant), so a crossing the line reading would hide is still reported.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_chordal import ChordalPlan, Line
from playability.playability_body_reach import body_can_hold
from playability.playability_hand_reach import ReachBody

_OCTAVE: int = 12


def _holdable(plan: ChordalPlan, *, extra: tuple[Fraction, Fraction, int], bodies: tuple[ReachBody, ...]) -> bool:
    """Whether every body holds what sounds, *extra* included, at each onset inside *extra*."""
    o, d, m = extra
    notes = [(part, n) for part, line in plan.lines.items() for n in line] + [(-1, extra)]
    onsets = sorted({t for _p, (t, _d, _m) in notes if o <= t < o + d})
    for t in onsets:
        for b in bodies:
            sounding = tuple(p for part, (s, dd, p) in notes if s <= t < s + dd and (part in b.voices or part == -1))
            if not body_can_hold(sounding, b.reach):
                return False
    return True


def struck_arrivals(*, plan: ChordalPlan, onsets: tuple[Fraction, ...], part: int, floor: int,
                    bodies: tuple[ReachBody, ...]) -> tuple[dict[int, Line], tuple[str, ...]]:
    """The bass's octave doubles at *onsets* (module docstring), and why each arrival that is not doubled is not."""
    out: list[tuple[Fraction, Fraction, int]] = []
    why: list[str] = []
    for t in onsets:
        note = next((n for n in plan.lines[part] if n[0] == t), None)
        if note is None:
            why.append(f"{t}: the bass strikes nothing there")
            continue
        o, d, m = note
        extra = (o, d, m - _OCTAVE)
        if m - _OCTAVE < floor:
            why.append(f"{t}: {m - _OCTAVE} lies under the bass hand's compass {floor}")
            continue
        if not _holdable(plan, extra=extra, bodies=bodies):
            why.append(f"{t}: the hands cannot hold {m - _OCTAVE} with what sounds")
            continue
        out.append(extra)
    return {part: tuple(out)}, tuple(why)
