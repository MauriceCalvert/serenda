"""Ride a head's contour on a chord's tones (the Fortspinnung spin).

Given a triad's pitch classes and a register anchor, build the chord-tone
ladder around the anchor and walk it by the head's contour: each mined interval
advances a number of ladder rungs (``leap_reach`` for a genuine move,
``step_reach`` for a sub-step inflection), clamped to the ladder ends. Strong-
beat consonance is automatic because every ladder rung is a chord tone -- the
reconciliation of spun figure vs strong-beat consonance the spec calls out.
"""

from fractions import Fraction

from figuration.fortspinnung.engine_library import RegisterProfile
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


def seat_on_pc(ladder: list[int], seat_pc: int, target: int) -> int:
    """The ladder index of the pitch-class-``seat_pc`` rung nearest ``target``
    (ties resolve to the lower rung -- descent-friendly). ``target`` is the
    register anchor at a sequence seam, or the exact diatonic step below the
    previous seat inside a sequence (``scale.step_below``), so a pinned stepwise
    line stays CONTINUOUS instead of wrapping at an octave boundary. Throws if
    the pin is not a chord tone: a
    pin dissonant against its chord cannot ride the chord-tone ladder (fix the
    engine's bass degree, or render it with a held texture)."""
    rungs = [k for k, m in enumerate(ladder) if m % 12 == seat_pc]
    assert rungs, (
        f"pinned bass pitch class {seat_pc} is not a chord tone of "
        f"{sorted({m % 12 for m in ladder})} -- fix the engine's bass degree, "
        f"or use a held texture"
    )
    best: int = rungs[0]
    for k in rungs[1:]:
        if abs(ladder[k] - target) < abs(ladder[best] - target):
            best = k
    return best


def ride_figure(
    head: HeadGesture, pcs: frozenset[int], anchor: int, reg: RegisterProfile,
    seat_pc: int | None = None, follow_from: int | None = None,
) -> tuple[list[int], list[Fraction]]:
    """The head's figure over ``pcs`` at ``anchor``: (MIDI notes, durations).
    The first note seats on the ladder rung nearest the anchor; each mined
    interval then steps by reach-scaled rungs in its own direction.

    ``seat_pc`` (an engine's pinned bass, when the LOW voice runs the figure)
    forces the seat to that pitch class, so the running line still articulates
    the engine's bass note at each chord change. ``follow_from`` (on an engine
    ``follow`` step) is the EXACT seat target one diatonic step below the
    previous chord's seat -- ``scale.step_below`` computed by the caller, which
    knows the key -- so the seat lands one true degree down (a second or the
    harmonic-minor augmented second) instead of re-anchoring; that is the
    per-unit transposition of the rosalia. Pin and follow compose: a pinned
    follow seat is the pin-pc rung nearest that target."""
    ladder = chord_tone_ladder(pcs, anchor, reg.ladder_half)
    assert ladder, f"empty chord-tone ladder for pcs {sorted(pcs)} at anchor {anchor}"
    target: int = anchor if follow_from is None else follow_from
    idx = _nearest_index(ladder, target) if seat_pc is None else seat_on_pc(ladder, seat_pc, target)
    mids: list[int] = [ladder[idx]]
    for iv in head.intervals_raw:
        mag = reg.leap_reach if abs(iv) >= reg.leap_threshold else reg.step_reach
        direction = 1 if iv > 0 else -1 if iv < 0 else 0
        idx = max(0, min(len(ladder) - 1, idx + direction * mag))
        mids.append(ladder[idx])
    n = min(len(mids), len(head.rhythm))
    return mids[:n], list(head.rhythm[:n])
