"""Natural-brass harmonic-series lock (#0106): a valveless trumpet / horn
sounds ONLY the partials of its fundamental, not a chromatic compass. The
harmonic set (natural_harmonics) and the per-note guard (harmonic_veto).
"""
from __future__ import annotations

import math

from playability.playability_reach_model import ActuatorReach


def natural_harmonics(fundamental: int, lo: int, hi: int) -> frozenset[int]:
    """The concert-MIDI pitches a valveless natural brass can sound within
    `[lo, hi]`: the harmonic series of `fundamental`, each partial rounded to
    the nearest equal-tempered semitone (#0106). Partial n sits
    `round(12*log2(n))` semitones above the fundamental, so the set is gapped
    low (wide-spaced partials) and dense high (crowded partials) -- the real
    natural-brass behaviour. The longer the tube (the lower the fundamental
    for a given range), the denser the reachable set, which is why a baroque
    horn is nearly chromatic in its top octave where a trumpet is still gapped.

    A pitch rounding to a non-tempered partial (the 7th, 11th, 13th -- the
    "out-of-tune" partials the player lipped in practice) lands on its natural
    rounded value; lipping/hand-stopping is a performance refinement past this
    model (it does not enumerate which partials a player would adjust)."""
    assert fundamental > 0, (
        f"natural_harmonics: fundamental must be positive concert MIDI, got "
        f"{fundamental}"
    )
    assert lo <= hi, f"natural_harmonics: empty range [{lo}, {hi}]"
    out: set[int] = set()
    n: int = 1
    while True:
        pitch: int = fundamental + round(12.0 * math.log2(n))
        if pitch > hi:
            break
        if pitch >= lo:
            out.add(pitch)
        n += 1
    return frozenset(out)


def harmonic_veto(pitch: int, actuator: ActuatorReach) -> str | None:
    """Return None if `pitch` is playable on `actuator`'s harmonic series (or
    the actuator has no harmonic lock -- every chromatic instrument); else a
    reason naming the breach (#0106). This is the guard side (D010) of the
    natural-brass pitch lock -- the per-note analogue of the range fault. A
    brass-scoring generator must PREVENT off-series pitches at source (D008);
    that preventer is wired when such a genre exists (none does today), exactly
    as the reach / leap vetoes wait on the chordal solve."""
    if actuator.harmonics is None:
        return None
    if pitch in actuator.harmonics:
        return None
    return (
        f"pitch {pitch} is not on actuator {actuator.name!r}'s harmonic series "
        f"(a valveless natural brass sounds only its partials, not a chromatic "
        f"compass); nearest playable: "
        f"{min(actuator.harmonics, key=lambda h: abs(h - pitch))}"
    )
