"""Register controller for the threaded spin -- the seat-safety crux (design 4.3).

The spin is HEARD through continuity + the harmonic wheel + the active bass, NOT a
register plunge, so the descending threaded line stays inside a bounded band. The figure
rides a chord-tone ladder ``[anchor-half, anchor+half]`` and clamps to its ends, so
keeping the ANCHOR inside ``[floor+half, ceil-half]`` puts the whole ladder -- hence every
figure note -- in compass BY CONSTRUCTION.

``refold_anchor`` renews the octave whenever the descending ``step_below`` target would
push the window below the floor, turning the pre-mortem's fatal risk (a line walking off
the bottom of the compass into the no-fallback range guard) into a seat-safety obligation
PROVEN before any render (tests/spun_thread_seat_test.py). Pure and deterministic (A005).
"""

# The chord-tone ladder half-window (semitones). Wide enough to carry the fort zone's contour
# (up to the ~two-octave spin-model sanity cap, folded by the ladder's reflect), narrow enough
# that the band [floor+half, ceil-half] stays at least an octave wide in the narrowest keyboard
# compass (one hand = 36 semitones: 36 - 2*11 = 14 >= 12), so some octave placement of any
# target always lands in the band (proven, step 3 / spun_thread_seat_test).
LADDER_HALF: int = 11

# The band must be at least an octave wide so every target's octave residue class has a
# placement inside it (a shift of 12 lands somewhere in any >= 12-wide window).
_MIN_BAND: int = 12


def refold_anchor(*, target_midi: int, half: int, floor: int, ceil: int) -> int:
    """``target_midi`` shifted by whole octaves so the ladder window ``[anchor-half,
    anchor+half]`` fits ``[floor, ceil]`` -- descent-biased (lifts only when the thread
    would breach the floor). Every ladder rung, hence every figure note, is then in compass
    by construction.

    Throws (never clamps) if the band is narrower than an octave: that is a seat-safety
    violation to fix at source (reduce ``LADDER_HALF`` or widen the compass), not paper
    over. The born-in-compass law forbids folding a stray pitch after the fact."""
    lo: int = floor + half
    hi: int = ceil - half
    assert hi - lo >= _MIN_BAND, (
        f"ladder half {half} leaves band [{lo}, {hi}] narrower than an octave in compass "
        f"[{floor}, {ceil}] -- no octave placement is guaranteed. Reduce LADDER_HALF or "
        f"widen the compass (seat-safety invariant, design 4.3/6)."
    )
    p: int = target_midi
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    assert lo <= p <= hi, (
        f"refold_anchor could not seat target {target_midi} in band [{lo}, {hi}]"
    )
    return p
