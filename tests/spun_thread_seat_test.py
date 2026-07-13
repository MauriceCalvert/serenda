"""Seat-safety PROOF for the threaded-spin register controller (design 4.3, 6, 7.3).

The pre-mortem's biggest risk (row 1, fatal): the descending thread runs off the bottom of
the compass into the no-fallback range guard on a legal seed. This proves ``refold_anchor``
keeps the whole ladder window in compass for the WORST case -- the narrowest keyboard hand,
the longest carrier span, a continuous descending thread -- so no legal seed can crash.

Per the build order (step 7) this proof MUST pass before any render runs. It is the one
step exempt from the "test only at the ear gate" ruling.
"""
import pytest

from figuration.spun_thread_seat import LADDER_HALF, refold_anchor
from theory.harmony_scale import step_below

# The narrowest keyboard compass: a single hand (harpsichord LH 29-65, RH 53-89 -- both
# 36 semitones). The controller must keep the ladder window inside this for every seat.
_FLOOR, _CEIL = 29, 65


def check_refold_keeps_window_in_compass_across_all_targets():
    """For ANY target (across two octaves either side of the compass), the refolded anchor's
    whole ladder window [anchor-half, anchor+half] fits [floor, ceil]. Falsifiable: a clamp
    that merely bounds the anchor (not the window) leaves the ladder ends out of range."""
    for target in range(_FLOOR - 24, _CEIL + 24):
        a = refold_anchor(target_midi=target, half=LADDER_HALF, floor=_FLOOR, ceil=_CEIL)
        assert a - LADDER_HALF >= _FLOOR, (target, a)
        assert a + LADDER_HALF <= _CEIL, (target, a)


def check_descending_thread_never_walks_off_the_bottom():
    """The seat-safety proof. Simulate the longest carrier span as a continuous descending
    ``step_below`` thread in A harmonic minor over 200 cycles -- far longer than any real
    wheel span -- and assert every refolded anchor keeps its ladder window in compass. The
    refold renews the octave BEFORE the floor is breached, so the line folds instead of
    falling out. Falsifiable: drop the refold and the window walks below the floor within a
    dozen cycles."""
    key_pc, mode = 9, "minor"
    prev = refold_anchor(target_midi=64, half=LADDER_HALF, floor=_FLOOR, ceil=_CEIL)
    for cycle in range(200):
        target = step_below(key_pc, mode, prev)   # thread one diatonic step down
        a = refold_anchor(target_midi=target, half=LADDER_HALF, floor=_FLOOR, ceil=_CEIL)
        assert a - LADDER_HALF >= _FLOOR, (cycle, a)
        assert a + LADDER_HALF <= _CEIL, (cycle, a)
        prev = a   # continue the thread from the (possibly refolded) anchor


def check_refold_stays_banded_in_both_hands():
    """The proof holds for both hands (soprano-led figure in the RH, bass-led in the LH):
    a descending thread stays banded in each. Falsifiable: a controller tuned to one compass
    breaches the other."""
    for floor, ceil in ((53, 89), (29, 65)):
        prev = refold_anchor(target_midi=(floor + ceil) // 2, half=LADDER_HALF,
                             floor=floor, ceil=ceil)
        for _ in range(120):
            target = step_below(9, "minor", prev)
            a = refold_anchor(target_midi=target, half=LADDER_HALF, floor=floor, ceil=ceil)
            assert floor <= a - LADDER_HALF and a + LADDER_HALF <= ceil, (floor, ceil, a)
            prev = a


def check_refold_asserts_when_band_too_narrow():
    """A compass narrower than 2*half + an octave has no guaranteed octave placement; refold
    THROWS (never clamps) -- the seat-safety guard fires loudly rather than folding a stray
    pitch. Falsifiable: proves the assert bites (band [50, 50] is empty of an octave)."""
    with pytest.raises(AssertionError, match="seat-safety"):
        refold_anchor(target_midi=50, half=LADDER_HALF, floor=40, ceil=60)
