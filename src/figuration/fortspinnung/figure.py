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
# The chord-tone ladder and pitch-class seat are RE-HOMED to theory (finding 0162 /
# design step 1); re-imported here (and re-exported for the tower's own callers -- a
# noqa keeps them in the module namespace) so no behaviour changes before deletion.
from theory.chord_ladder import (  # noqa: F401
    chord_tone_ladder,
    nearest_index as _nearest_index,
    seat_on_pc,
)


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
