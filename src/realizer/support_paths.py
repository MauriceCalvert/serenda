"""The runner's per-slot path rules over a struck support (docs/Tier3_Design/toccata.md S6d.3, S6d.6): its candidate
first notes, its window, the false-relation guard, its scale-ladder paths and its last slot. Split out of
`realizer.support_runner` at the M008 gate.
"""
from __future__ import annotations

from common.domain import HarmonicSlot
from realizer.line_steps import chord_positions, scale_positions, sounding
from realizer.step_paths import step_paths
from register.skeleton import PosMidi

_PITCH_CLASSES: int = 12
_TOP_KEY: int = 127                               # the scale ladder spans every key; the window filters it


def candidates(*, pm: PosMidi, slot: HarmonicSlot, floor: int, ceiling: int, near: int | None, moves: int,
                heading: int) -> list[int]:
    """The slot's chord positions inside [floor, ceiling]: with no *near*, the one nearest the window's middle first;
    else those about half of *moves* from *near* first, travelling *heading* before turning back, never *near*
    itself before another."""
    cands: list[int] = chord_positions(pm=pm, slot=slot, lo=floor, hi=ceiling)
    assert cands, (f"no tone of {slot.numeral} in {slot.local_key} lies in the runner's window {floor}-{ceiling}: the "
                   f"support's top plus the gap leaves the runner no room")
    if near is None:
        centre: float = (floor + ceiling) / 2
        return sorted(cands, key=lambda q: (abs(sounding(pos=q, pm=pm, slot=slot) - centre), q))
    want: int = max(1, moves // 2)
    return sorted(cands, key=lambda q: (q == near, abs(abs(q - near) - want), (q - near) * heading < 0, q))


def path_ok(*, path: list[int], pm: PosMidi, slot: HarmonicSlot, floor: int, ceiling: int) -> bool:
    return all(floor <= sounding(pos=q, pm=pm, slot=slot) <= ceiling for q in path)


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


def last_run(*, head: int, n: int, goal: int, pm: PosMidi, slot: HarmonicSlot, window: tuple[int, int],
              witness: str) -> list[int]:
    """The last slot: from its first note into a chord tone near *goal* (the close's seat) -- the nearest whose
    path, turning where it has notes to spare, stays in the window."""
    ends: list[int] = sorted(chord_positions(pm=pm, slot=slot, lo=window[0], hi=window[1]),
                             key=lambda q: (abs(sounding(pos=q, pm=pm, slot=slot) - goal), q))
    for end in ends:
        fitting = [p for p in scale_ways(pm=pm, slot=slot, start=head, target=end, n=n)
                   if path_ok(path=p, pm=pm, slot=slot, floor=window[0], ceiling=window[1])]
        if fitting:
            return fitting[0]
    assert False, (f"support {witness}: no path of {n} notes from {sounding(pos=head, pm=pm, slot=slot)} into a tone "
                   f"of {slot.numeral} stays in the runner's last window {window}")
