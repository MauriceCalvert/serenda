"""The arch-monotonicity invariant (prelude_refactor_plan.md S9.2 -- the
silent-harmony landmine).

voice_spreads assumes the register arch ONLY EVER RAISES the figure: the
per-chord figure floor ``arch_anchor(i) - ladder_half`` never drops below the
BASE floor ``soprano_anchor - ladder_half``. Because the floor bounds the
inner-tone band (``range(bass+1, floor)``), a dip can shrink the band to empty
and SILENTLY kill a suspension chain (or crash the assert). The directed
climax (Phase 1b) re-points the arch peak; it MUST preserve this invariant.

These checks make the assumption explicit and TESTED before the trajectory is
touched, and are FALSIFIABLE: a trajectory that dips below the base floor is
detected by the very predicate the invariant asserts.
"""

import math

from figuration.fortspinnung.arch import arch_anchor
from figuration.fortspinnung.engine_library import load_register

_REG = load_register("low")
# Plan lengths that span the shipped range: a short planner batch (~20 chords)
# up to a long full prelude (repeats=3 on the grand tour is ~140 chords).
_STEP_COUNTS: tuple[int, ...] = (8, 12, 20, 41, 88, 141)


def _min_arch_lift(steps: int) -> int:
    """The smallest amount the arch raises the figure over the base soprano
    anchor across a plan of ``steps`` chords -- the invariant's quantity: it
    must never be negative (a negative lift is a dipped floor)."""
    return min(arch_anchor(_REG, i, steps) - _REG.soprano_anchor for i in range(steps))


def check_the_arch_only_ever_raises_the_figure() -> None:
    """INVARIANT: for every chord of every plan length, the arch anchor sits at
    or above the base soprano anchor, so the figure floor never drops below the
    base floor. The endpoints (sin = 0) sit exactly at the base; the interior
    rises. This is what lets voice_spreads assume a widening inner band."""
    for steps in _STEP_COUNTS:
        assert _min_arch_lift(steps) == 0, (
            f"steps={steps}: the arch dips {_min_arch_lift(steps)} below the base "
            f"soprano anchor -- floors drop and a suspension chain can silently die"
        )
        # And the interior genuinely rises (the arch is not flat).
        peak = max(arch_anchor(_REG, i, steps) - _REG.soprano_anchor for i in range(steps))
        assert peak == _REG.arch, f"steps={steps}: arch peak {peak} != profile arch {_REG.arch}"


def check_the_invariant_predicate_catches_a_dip() -> None:
    """FALSIFIABLE: a trajectory that dips below the base (a full sine shifted
    negative -- what an ill-designed climax could produce) makes the invariant
    quantity negative, so the predicate the real check asserts would REJECT it.
    Proves the guard is not vacuously true."""
    def dipping(i: int, steps: int) -> int:
        # A cosine bump dips negative on the flanks: exactly the shape S9.2
        # warns a re-pointed peak must not take.
        return _REG.soprano_anchor + round(_REG.arch * math.cos(2 * math.pi * i / (steps - 1)))

    steps = 41
    worst = min(dipping(i, steps) - _REG.soprano_anchor for i in range(steps))
    assert worst < 0, "the dipping fixture must actually dip (else the guard is vacuous)"
