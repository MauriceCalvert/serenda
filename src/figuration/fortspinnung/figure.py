"""Ride a head's contour on a chord's tones (the Fortspinnung spin).

Given a triad's pitch classes and a register anchor, build the chord-tone
ladder around the anchor and walk it by the head's contour: each mined interval
advances a number of ladder rungs (``leap_reach`` for a genuine move,
``step_reach`` for a sub-step inflection), clamped to the ladder ends. Strong-
beat consonance is automatic because every ladder rung is a chord tone -- the
reconciliation of spun figure vs strong-beat consonance the spec calls out.
"""

from fractions import Fraction

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.heads import HeadGesture


def chord_tone_ladder(pcs: frozenset[int], anchor: int, half: int) -> list[int]:
    """The ascending MIDI notes within ``[anchor-half, anchor+half]`` whose
    pitch class is a chord tone -- the rungs the figure steps between."""
    return [m for m in range(anchor - half, anchor + half + 1) if m % 12 in pcs]


def _nearest_index(ladder: list[int], anchor: int) -> int:
    """The ladder index nearest ``anchor``; ties resolve to the lower rung
    (ascending scan with a strict improve, matching the probe's ``min``)."""
    best: int = 0
    for k in range(1, len(ladder)):
        if abs(ladder[k] - anchor) < abs(ladder[best] - anchor):
            best = k
    return best


def ride_figure(
    head: HeadGesture, pcs: frozenset[int], anchor: int, reg: RegisterProfile,
) -> tuple[list[int], list[Fraction]]:
    """The head's figure over ``pcs`` at ``anchor``: (MIDI notes, durations).
    The first note seats on the ladder rung nearest the anchor; each mined
    interval then steps by reach-scaled rungs in its own direction."""
    ladder = chord_tone_ladder(pcs, anchor, reg.ladder_half)
    assert ladder, f"empty chord-tone ladder for pcs {sorted(pcs)} at anchor {anchor}"
    idx = _nearest_index(ladder, anchor)
    mids: list[int] = [ladder[idx]]
    for iv in head.intervals_raw:
        mag = reg.leap_reach if abs(iv) >= reg.leap_threshold else reg.step_reach
        direction = 1 if iv > 0 else -1 if iv < 0 else 0
        idx = max(0, min(len(ladder) - 1, idx + direction * mag))
        mids.append(ladder[idx])
    n = min(len(mids), len(head.rhythm))
    return mids[:n], list(head.rhythm[:n])
