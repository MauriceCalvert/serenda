"""The STRIKES of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3): one each HALF BAR -- every part sounds a
head there, and the half bar's cell moves them after it -- inside each harmony slot, with the slot's root for the bass.
The bass's octave is chosen later, with its line (`planner.chordal_bass`); here it is the root's in [floor, ceiling]
nearest the bass before (the body's first, nearest the opening's last bass, *near*).

A strike never outlasts its half bar (L006): a slot of a whole bar is struck twice, its harmony re-sounded, as Bach's
913 re-strikes its chords inside one harmony.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import ChordalStrike

_PITCH_CLASSES: int = 12


def _bass(*, pc: int, floor: int, ceiling: int, near: int | None) -> int:
    """The MIDI of *pc* in [floor, ceiling] nearest *near* (the lowest where None)."""
    options: list[int] = list(range(floor + (pc - floor) % _PITCH_CLASSES, ceiling + 1, _PITCH_CLASSES))  # lawcheck: L028
    assert options, f"no pitch of class {pc} lies in the bass window {floor}-{ceiling}"
    return options[0] if near is None else min(options, key=lambda m: (abs(m - near), m))


def plan_strikes(*, slots: list[HarmonicSlot], start: Fraction, end: Fraction, value: Fraction, floor: int,
                 ceiling: int, near: int | None) -> tuple[ChordalStrike, ...]:
    """The struck chords of [start, end) over *slots*, each *value* long at most (module docstring)."""
    out: list[ChordalStrike] = []
    for slot in slots:
        t, until = max(slot.start, start), min(slot.end, end)
        opens: bool = True
        while t < until:
            d: Fraction = min(value, until - t)
            bass: int = _bass(pc=slot.root_pc, floor=floor, ceiling=ceiling, near=out[-1].bass if out else near)
            out.append(ChordalStrike(onset=t, duration=d, bass=bass, opens_slot=opens))
            opens = False
            t += d
    assert out, f"no harmony slot lies in the chordal body {start}-{end}"
    return tuple(out)
