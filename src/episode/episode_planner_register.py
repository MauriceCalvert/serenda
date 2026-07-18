"""Register targets for episode voices.

Interpolates each voice's register between instrument mid-register and apex
by the arc tension, enforces a minimum width, and compresses adjacent
voices toward each other (proximity coupling).  Split out of
episode_planner for M008 size.
"""
from __future__ import annotations

from common.domain import DramaturgicArc, Instrument, Scoring


# Minimum register width in semitones (arc_planner spec)
_MIN_REGISTER_WIDTH: int = 7

# Proximity coupling: compress adjacent voices until the upper register's
# floor is within this many semitones of the lower register's ceiling.
_PROXIMITY_GAP_MAX: int = 16


def _voice_register(
    inst: Instrument,
    voice: int,
    voice_count: int,
    tension: float,
    *,
    pull_to_middle: bool,
) -> tuple[int, int]:
    """Register band for one voice at a given tension.

    Interpolates width between instrument mid-register (tension 0) and a
    wider apex band (tension 1), optionally pulls the two voices' centres
    toward the texture middle (`pull_to_middle`), and enforces the minimum
    width floor.
    """
    # Registers budget against the tessitura band (#0018 ceiling,
    # v1_5 OD-C floor), not the absolute compass; the hard range
    # stays the checker's.
    lo: int = inst.planning_low()
    hi: int = inst.planning_high()
    rng: int = hi - lo
    centre: int = (lo + hi) // 2
    # Pull the two voices' centres a sixth of their range toward the texture
    # middle so the solver keeps them close for imitative dialogue. This is a
    # CONSORT device -- two distinct instruments that otherwise sit far apart.
    # A two-hand keyboard shares one physical body and its hands already have
    # deliberately separated tessiture, so the caller disables the pull there
    # (finding 0169): on the keyboard the pull dragged the right hand down and
    # the left hand up into their single overlap octave, where a voice-exchange
    # sat a 2nd/3rd apart and smeared -- a texture with no precedent in Bach's
    # two-part inventions (the hands sit a median octave-plus apart and never
    # smear a sustained 2nd/3rd).
    if voice_count == 2 and pull_to_middle:
        centre += -(rng // 6) if voice == 0 else (rng // 6)

    width: int = max(_MIN_REGISTER_WIDTH, int(rng * (0.3 + 0.4 * tension)))
    half_w: int = width // 2

    reg_lo: int = max(lo, centre - half_w)
    reg_hi: int = min(hi, centre + half_w)

    # Enforce minimum width
    if reg_hi - reg_lo < _MIN_REGISTER_WIDTH:
        reg_hi = min(hi, reg_lo + _MIN_REGISTER_WIDTH)
        if reg_hi - reg_lo < _MIN_REGISTER_WIDTH:
            reg_lo = max(lo, reg_hi - _MIN_REGISTER_WIDTH)

    return (reg_lo, reg_hi)


def _couple_adjacent_registers(
    register: dict[int, tuple[int, int]],
) -> None:
    """Compress adjacent voices toward each other in place (entry_planner S11).

    Narrow each pair of adjacent registers until the upper register's floor
    is within _PROXIMITY_GAP_MAX semitones of the lower register's ceiling,
    without narrowing either below the minimum width. Uncoupled registers
    let the solver place the voices a 3rd octave apart.
    """
    voices_sorted: list[int] = sorted(register)
    for hi_v, lo_v in zip(voices_sorted, voices_sorted[1:]):
        gap: int = register[hi_v][0] - register[lo_v][1]
        while gap > _PROXIMITY_GAP_MAX:
            new_lo: tuple[int, int] = (register[lo_v][0], register[lo_v][1] + 1)
            new_hi: tuple[int, int] = (register[hi_v][0] - 1, register[hi_v][1])
            if (
                new_lo[1] - new_lo[0] < _MIN_REGISTER_WIDTH
                or new_hi[1] - new_hi[0] < _MIN_REGISTER_WIDTH
            ):
                break
            register[lo_v] = new_lo
            register[hi_v] = new_hi
            gap = register[hi_v][0] - register[lo_v][1]


def _compute_register(
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    voice_count: int,
    bar: int,
) -> dict[int, tuple[int, int]]:
    """Simplified register targets for all voices at *bar*.

    Interpolates between instrument mid-register at bar 1 and apex at
    climax bar.  Ensures minimum _MIN_REGISTER_WIDTH semitones.
    """
    register: dict[int, tuple[int, int]] = {}

    # The centre-pull in _voice_register is a consort device (draw two distinct
    # instruments together for dialogue); a two-hand keyboard whose voices ride
    # one physical body must not use it (finding 0169). Two voices share a body
    # iff Scoring.voice_bodies() gives them the same id -- a keyboard's hands
    # ("harpsichord", "harpsichord") share one; a consort's voices are distinct.
    bodies: dict[int, str] = scoring.voice_bodies()
    distinct_bodies: bool = len(
        {bodies[v] for v in range(voice_count) if v in bodies}
    ) > 1

    for voice in range(voice_count):
        inst = scoring.assignments.get(voice)
        if inst is None:
            continue
        bar_idx: int = max(0, min(bar - 1, len(arc.tension_curve) - 1))
        tension: float = arc.tension_curve[bar_idx]
        register[voice] = _voice_register(
            inst=inst, voice=voice, voice_count=voice_count, tension=tension,
            pull_to_middle=distinct_bodies,
        )

    # Proximity coupling (entry_planner S11, register level): compress
    # adjacent voices toward each other.
    _couple_adjacent_registers(register=register)

    return register
