"""The evolved prelude recipe (prelude_refactor_plan.md Phase 2, knob ii): the
magnitude-respecting slot rider wired onto the STATIC legs of the grand tour.

The classic rider collapses every mined interval to +-2 / +-1 ladder rungs, so
every chord ships the identical arpeggio contour (root-ii predictability). The
slot rider follows the head's REAL interval magnitudes. These checks pin that
the evolved form wires it (it is LIVE -- the music differs from classic grand),
renders end to end through every static leg including the suspend and lock
legs, keeps the 1/16 grid (the operator's 2026-07-03 ruling), and leaves the
DIALOGUE legs on the classic surface (dialogue forbids slot riders).
"""

from fractions import Fraction

from figuration.fortspinnung.engine import load_register
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.forms import load_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.prelude import step_spans
from figuration.fortspinnung.scale import triad
from figuration.fortspinnung.slot_figure import StepFigure, ride_slots

_HOME = Key(0, "major")


def check_evolved_wires_the_magnitude_rider_and_stays_on_the_grid() -> None:
    ev, plan, head, end = compose_full_prelude(
        home=_HOME, notes=5, repeats=2, form=load_form("evolved"))
    grand, _, _, _ = compose_full_prelude(home=_HOME, notes=5, repeats=2)
    # LIVE: the magnitude contour changed the rendered music vs classic grand.
    assert ev != grand, "the evolved form is inert -- it changed no note"
    # It renders end to end and the spans tile the piece exactly.
    assert end == sum(step_spans(plan, head), Fraction(0)) + Fraction(1, 2)
    # Some chords ride the slot rider (the knob is actually wired) ...
    assert any(ps.figure.slots for ps in plan), "no slot figures were wired"
    # ... but every figure stays on the 1/16 grid (no augmented 8ths).
    assert all(ps.figure.grain == Fraction(1, 16) for ps in plan), (
        "the evolved map must stay on the 1/16 grid (operator 2026-07-03)"
    )
    # DIALOGUE legs (lead_high set) keep the classic surface: no slot riders.
    assert all(not ps.figure.slots for ps in plan if ps.lead_high is not None), (
        "a dialogue chord must ride the classic 16th surface (answer machinery)"
    )


def check_slot_rider_is_not_a_fallback_to_classic() -> None:
    """Rider-level non-fallback: on a head carrying a leap (20 tenths = a third)
    then a step (10 tenths = a second), the classic rider COLLAPSES both to the
    same 2-rung move (|iv| >= leap_threshold for both), while the magnitude
    rider realises the leap as two diatonic steps and the step as one. So the
    two riders produce DIFFERENT contours. Falsifiable: identical output would
    mean the wired knob is inert -- a silent fallback to the classic ladder."""
    head = HeadGesture(name="probe", notes=3, intervals_raw=(20, 10),
                       rhythm=(Fraction(1, 16),) * 3)
    reg = load_register("low")
    pcs, _ = triad(0, "major", 1)   # C major tonic triad
    classic, _ = ride_figure(head, pcs, reg.soprano_anchor, reg)
    slots, _ = ride_slots(head, key_pc=0, mode="major", pcs=pcs,
                          anchor=reg.soprano_anchor, reg=reg, fig=StepFigure(slots=True))
    assert classic != slots, "the slot rider fell back to the classic contour (inert)"
    # The magnitude rider's leap (2 diatonic steps) travels farther than its
    # step (1 diatonic step); the classic rider collapses both to 2 rungs.
    assert abs(slots[1] - slots[0]) > abs(slots[2] - slots[1]), (
        f"the slot rider did not respect magnitude: leap {slots[1] - slots[0]} vs "
        f"step {slots[2] - slots[1]}"
    )
