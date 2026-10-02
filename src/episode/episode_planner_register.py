"""Register targets for episode voices.

Interpolates each voice's register between instrument mid-register and apex
by the arc tension, enforces a minimum width, and compresses adjacent
voices toward each other (proximity coupling).  Split out of
episode_planner for M008 size.
"""
from __future__ import annotations

from common.constants_formation import PAIR_SHARED
from common.domain import DramaturgicArc, Instrument, Scoring
from common.domain_formation import Formation
from common.imitative_parts import vertical_order


# Minimum register width in semitones (arc_planner spec)
_MIN_REGISTER_WIDTH: int = 7

# Proximity coupling: compress adjacent voices until the upper register's
# floor is within this many semitones of the lower register's ceiling.
_PROXIMITY_GAP_MAX: int = 16

# Non-overlap floor: the upper voice's register floor must stay at least this
# many semitones ABOVE the lower voice's ceiling, so the two bands never overlap.
# The tension term in _voice_register WIDENS both bands toward the climax (unlike
# the entry planner's register_target, which narrows them), so at high tension the
# bands grow into each other and the free episode figuration collides -- a smeared
# sustained 2nd/3rd or an outright unison (#0325), the texture Bach's two-part
# writing never produces (finding 0169: the hands "sit a median octave-plus apart
# and never smear"). The entry planner enforces the same non-overlap via S10; the
# episode planner did not, until here.
_MIN_VOICE_GAP: int = 3


def _voice_register(inst: Instrument, tension: float) -> tuple[int, int]:
    """Register band for one voice at a given tension.

    Interpolates width between instrument mid-register (tension 0) and a
    wider apex band (tension 1), centred on the instrument's own planning band,
    and enforces the minimum width floor.
    """
    # Registers budget against the tessitura band (#0018 ceiling,
    # v1_5 OD-C floor), not the absolute compass; the hard range
    # stays the checker's.
    lo: int = inst.planning_low()
    hi: int = inst.planning_high()
    rng: int = hi - lo
    centre: int = (lo + hi) // 2
    # Each voice centres on its own instrument's planning band. (The consort centre
    # pull that drew two DISTINCT instruments toward the texture middle is gone with
    # stage M4: restricted to one body, as nvoice_parts.md S10.6 item 121 rules, a
    # device that ran only across bodies runs nowhere -- two players keep their own
    # registers until T1 plans their homes. A keyboard's hands never took it, 0169.)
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


def _neighbours(
    register: dict[int, tuple[int, int]], formation: Formation,
) -> list[tuple[int, int]]:
    """The (upper, lower) neighbour pairs the coupling and the non-overlap floor walk: consecutive parts of the
    formation's vertical order WITHIN one body (`common.imitative_parts.vertical_order`; stage M4, nvoice_parts.md
    S10.6 item 121: between two players no order holds, so neither device runs across bodies)."""
    ordered: tuple[int, ...] = vertical_order(formation, register)
    return [(a, b) for a, b in zip(ordered, ordered[1:]) if formation.pair_class(a, b) == PAIR_SHARED]


def _couple_adjacent_registers(
    register: dict[int, tuple[int, int]],
    formation: Formation,
) -> None:
    """Compress adjacent voices toward each other in place (entry_planner S11).

    Narrow each pair of adjacent registers (`_neighbours`) until the upper register's
    floor is within _PROXIMITY_GAP_MAX semitones of the lower register's ceiling,
    without narrowing either below the minimum width. Uncoupled registers
    let the solver place the voices a 3rd octave apart.
    """
    for hi_v, lo_v in _neighbours(register, formation):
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


def _separate_overlapping_registers(
    register: dict[int, tuple[int, int]],
    formation: Formation,
) -> None:
    """Push adjacent voices' bands apart in place until they no longer overlap.

    The dual of _couple_adjacent_registers (which compresses a pair that is too FAR
    apart): this lifts the upper voice's floor and drops the lower voice's ceiling to
    a boundary between their two centres, so the bands keep at least _MIN_VOICE_GAP
    semitones of clear air and the two lines cannot collapse to a sustained unison
    (#0325). Never narrows a band below _MIN_REGISTER_WIDTH; where the split cannot
    honour both the gap and the width (a compass too tight to seat two voices apart)
    it leaves the pair untouched -- the seat gate then rejects a colliding candidate.
    The pairs are `_neighbours`, the upper member first.
    """
    for hi_v, lo_v in _neighbours(register, formation):
        hi_lo, hi_hi = register[hi_v]
        lo_lo, lo_hi = register[lo_v]
        if hi_lo - lo_hi >= _MIN_VOICE_GAP:
            continue
        # Boundary = midpoint of the two band centres; split symmetrically about it.
        centre_mid: int = (hi_lo + hi_hi + lo_lo + lo_hi) // 4
        half_gap: int = (_MIN_VOICE_GAP + 1) // 2
        new_hi: tuple[int, int] = (centre_mid + half_gap, hi_hi)
        new_lo: tuple[int, int] = (lo_lo, centre_mid - half_gap)
        if (
            new_hi[1] - new_hi[0] >= _MIN_REGISTER_WIDTH
            and new_lo[1] - new_lo[0] >= _MIN_REGISTER_WIDTH
        ):
            register[hi_v] = new_hi
            register[lo_v] = new_lo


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
    formation: Formation | None = scoring.formation
    assert formation is not None, (
        f"episode register at bar {bar}: the neighbour pairs (one body only) read the scoring's "
        f"FORMATION, and this scoring carries none; score it with driver_scoring.scoring_from_formation "
        f"(a test: tests/formed_scoring.formed, on a formation whose bodies are the instruments')")

    for voice in range(voice_count):
        inst = scoring.assignments.get(voice)
        if inst is None:
            continue
        bar_idx: int = max(0, min(bar - 1, len(arc.tension_curve) - 1))
        tension: float = arc.tension_curve[bar_idx]
        register[voice] = _voice_register(inst=inst, tension=tension)

    # Proximity coupling (entry_planner S11, register level): compress
    # adjacent voices toward each other.
    _couple_adjacent_registers(register=register, formation=formation)

    # Non-overlap floor (the dual of the coupling): the tension term above widens
    # both bands toward the climax, so at high tension they grow into each other;
    # push them back apart so the two lines cannot smear or collapse to a unison.
    _separate_overlapping_registers(register=register, formation=formation)

    return register
