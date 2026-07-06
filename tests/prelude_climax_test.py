"""The directed register climax (prelude_refactor_plan.md fix B, Phase 1b).

The pre-climax engine widened the register on a SYMMETRIC half-sine peaking at
the geometric midpoint -- decoupled from the harmony (plan S2). The directed
climax re-points that apex to the DOMINANT leg (the last key-run before the
doorstep lock) and dissolves back to the base register by the lock. These
checks pin that the change is LIVE (it moves notes -- not an inert knob), that
the apex genuinely sits at the dominant leg, that it only ever RAISES the
figure (the S9.2 invariant), and that the lock stays at base so the operator-
approved low pedal liquidation is untouched.
"""

from fractions import Fraction

from figuration.fortspinnung.arch import arch_anchor
from figuration.fortspinnung.engine_library import load_register
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import climax_span, render_prelude

_REG = load_register("low")


def check_directed_climax_is_live_and_peaks_at_the_dominant() -> None:
    """FALSIFIABLE: the directed climax must change the rendered music (an inert
    knob would leave it byte-identical to the symmetric render), and the arch
    apex must land on the dominant leg -- meaningfully before the lock -- not
    the geometric midpoint."""
    for home in (Key(0, "major"), Key(9, "minor")):
        directed, plan, head, _ = compose_full_prelude(home=home, notes=5, repeats=2)
        symmetric, _ = render_prelude(plan=plan, head=head, reg=_REG,
                                      base=Fraction(0), voiced=True, climax=None)
        assert directed != symmetric, (
            f"home {home}: the directed climax is inert -- it changed no note"
        )
        peak, plateau = climax_span(plan, len(load_ending_lock()))
        steps = len(plan)
        directed_arch = [arch_anchor(_REG, i, steps, peak=peak, plateau=plateau)
                         for i in range(steps)]
        symmetric_arch = [arch_anchor(_REG, i, steps) for i in range(steps)]
        # The apex sits at the doorstep (peak), and the symmetric arch's apex is
        # near the geometric midpoint: the climax MOVED late, toward the dominant.
        assert directed_arch[peak] == max(directed_arch), (
            f"home {home}: the doorstep {peak} is not at the arch apex"
        )
        directed_apex = max(range(steps), key=lambda j: directed_arch[j])
        symmetric_apex = symmetric_arch.index(max(symmetric_arch))
        assert directed_apex > symmetric_apex + steps // 8, (
            f"home {home}: directed apex {directed_apex} did not move meaningfully "
            f"past the symmetric apex {symmetric_apex}"
        )
        # The build spans the whole journey (a real, gradual climb).
        assert peak >= steps // 2, (
            f"home {home}: doorstep {peak} of {steps} -- the build is not piece-scale"
        )


def check_directed_climax_only_raises_and_frees_the_lock() -> None:
    """The arch never dips below the base (S9.2 monotonicity), and every lock
    step sits exactly at the base soprano anchor -- so the pedal-point
    liquidation renders with the same low floor the operator approved."""
    _, plan, _, _ = compose_full_prelude(home=Key(0, "major"), notes=5, repeats=2)
    peak, plateau = climax_span(plan, len(load_ending_lock()))
    steps = len(plan)
    for i in range(steps):
        a = arch_anchor(_REG, i, steps, peak=peak, plateau=plateau)
        assert a >= _REG.soprano_anchor, f"chord {i}: arch {a} dipped below base"
    for j in range(plateau, steps):
        a = arch_anchor(_REG, j, steps, peak=peak, plateau=plateau)
        assert a == _REG.soprano_anchor, (
            f"lock chord {j}: arch {a} != base {_REG.soprano_anchor} -- the lock "
            f"must dissolve at base so the low pedal is untouched"
        )
