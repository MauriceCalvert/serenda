"""Where a dux note may sit: the band's scale ladder, and the motive's target.

Every candidate is the slot's own scale -- diatonic to the local key, except that a
degree the slot RAISES (the leading tone under a minor dominant) is offered raised
and its natural form withdrawn. So the chromatic warrant (L007/L010) is satisfied by
construction, and no cross-relation is possible either: the two forms of a degree are
never both on offer inside a slot, and the comes -- the dux an exact octave away, from
the same position of the same ground cycle, hence the same chord -- inherits exactly
the same pitch classes. Without the raise a minor canon has no leading tone at all
and its dominant sounds modal; with it the V is a real dominant.

Candidates are drawn from a NARROW neighbourhood of the motivic target (the
subject's degree for this position, seated near the previous note). That
neighbourhood is the reason a canon is hard: the dux must both sing the motive
and stay consonant with its own past. Widening it would buy feasibility by
dissolving the motive, which is the degrading fallback L021 forbids -- so when
the neighbourhood is exhausted the draw fails and a different subject is tried.
"""

from common.domain import HarmonicSlot
from theory.grid_harmony import natural_scale_pcs

# How far, in DIATONIC steps of the band ladder, a dux note may stray from the
# motivic target. 2 = the target, its neighbours and their neighbours (5 seats):
# enough for the harmony to be met, tight enough that the subject stays audible.
_MOTIVE_TOLERANCE_STEPS: int = 2


def slot_pc(*, degree: int, slot: HarmonicSlot) -> int:
    """The pitch class of *degree* AS THE SLOT SPELLS IT: raised when the slot raises
    that degree (a minor dominant's leading tone), natural otherwise."""
    natural: int = natural_scale_pcs(key=slot.local_key)[(degree - 1) % 7]
    return (natural + 1) % 12 if natural in slot.raised_natural_pcs else natural


def band_ladder(*, band: tuple[int, int], slot: HarmonicSlot) -> tuple[int, ...]:
    """The ascending MIDI seats of the slot's scale inside the dux band."""
    pcs: frozenset[int] = frozenset(
        slot_pc(degree=d, slot=slot) for d in range(1, 8)
    )
    ladder: tuple[int, ...] = tuple(
        m for m in range(band[0], band[1] + 1) if m % 12 in pcs
    )
    assert ladder, (
        f"no scale seat of {slot.local_key} inside the dux band {band} -- the band "
        f"is narrower than a scale step, which cannot happen for an octave canon"
    )
    return ladder


def sequenced_degree(*, degree: int, slot: HarmonicSlot) -> int:
    """The motive's step SEQUENCED onto the slot's chord -- counted from the chord's
    root instead of from the tonic, so the same cell sounds a fourth higher over IV
    and a fifth higher over V. Without this the ground is INAUDIBLE in the dux: the
    cell sings the same pitches over every chord, and two bars of a I-IV-V-I ground
    come out literally identical (measured, before this was added)."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    assert slot.root_pc % 12 in pcs, (
        f"chord root pc {slot.root_pc} is not diatonic to {slot.local_key}; a canon "
        f"ground may only state diatonic degrees (fix the genre's `ground:`)"
    )
    return ((degree - 1) + pcs.index(slot.root_pc % 12)) % 7 + 1


def degree_seat(
    *, ladder: tuple[int, ...], slot: HarmonicSlot, degree: int, near: int,
) -> int:
    """The ladder seat of *degree* nearest *near* -- the motive's target."""
    wanted: int = slot_pc(degree=degree, slot=slot)
    seats: list[int] = [p for p in ladder if p % 12 == wanted]
    assert seats, (
        f"degree {degree} of {slot.local_key} has no seat in the dux band "
        f"{(ladder[0], ladder[-1])}; an octave-wide band always holds every degree"
    )
    return min(seats, key=lambda p: (abs(p - near), p))


def motive_candidates(*, ladder: tuple[int, ...], target: int, prev: int) -> list[int]:
    """The seats within the motive tolerance of *target*, nearest the target first
    (ties to the seat nearest the previous note, then to the lower seat)."""
    index: int = ladder.index(target)
    low: int = max(0, index - _MOTIVE_TOLERANCE_STEPS)
    near: list[int] = list(ladder[low:index + _MOTIVE_TOLERANCE_STEPS + 1])
    return sorted(near, key=lambda p: (abs(p - target), abs(p - prev), p))
