"""The runner's per-slot path rules over a struck support (docs/Tier3_Design/toccata.md S6d.3, S6d.6): the
false-relation guard and its scale-ladder paths, read by the four-part support's runner (`realizer.support_beats`)
and inner parts (`planner.support_inner`). The two-part support's first-note candidates, window test and last slot
went with it (2026-10-09: every sectional support carries inner parts).
"""
from __future__ import annotations

from common.domain import HarmonicSlot
from realizer.line_steps import scale_positions, sounding
from realizer.step_paths import step_paths
from register.skeleton import PosMidi

_PITCH_CLASSES: int = 12
_TOP_KEY: int = 127                               # the scale ladder spans every key; the window filters it


def no_false_relation(*, path: list[int], pm: PosMidi, slot: HarmonicSlot, following: HarmonicSlot,
                       head: int) -> bool:
    """Whether the slot's LAST note avoids the natural of a pitch class the FOLLOWING slot raises -- the support
    strikes the raised form right after it, and the two forms back to back in two voices are a false relation
    (S6d.6: G4 against G#3, Bob Dm/1002) -- unless the line itself steps straight into it. Earlier in the slot the
    natural is the slot's own scale, as Bach's passing lines have it."""
    raised: frozenset[int] = frozenset((pc + 1) % _PITCH_CLASSES for pc in following.raised_natural_pcs  # lawcheck: L028
                                       if pc not in slot.raised_natural_pcs)
    last: int = sounding(pos=path[-1], pm=pm, slot=slot)
    return (last + 1) % _PITCH_CLASSES not in raised or sounding(pos=head, pm=pm, slot=following) == last + 1  # lawcheck: L028


def scale_ways(*, pm: PosMidi, slot: HarmonicSlot, start: int, target: int, n: int) -> list[list[int]]:
    """`step_paths` from position *start* to the position nearest *target*, walked on the slot's SCALE ladder
    (`line_steps.scale_positions`: no augmented second over a raised seventh), as positions."""
    ladder: list[int] = scale_positions(pm=pm, slot=slot, lo=0, hi=_TOP_KEY)
    at: int = ladder.index(start)
    to: int = min(range(len(ladder)), key=lambda i: (abs(sounding(pos=ladder[i], pm=pm, slot=slot)
                                                         - sounding(pos=target, pm=pm, slot=slot)), i))
    return [[ladder[i] for i in p] for p in step_paths(start=at, target=to, n=n) if all(0 <= i < len(ladder) for i in p)]
