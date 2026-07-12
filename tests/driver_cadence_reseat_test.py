"""reseat_cadence_seams regression: no-op on a zero-shared-cadence genre (#0161).

The #0150 final-cadence octave reseat did ``max(plan.cadences)`` UNCONDITIONALLY,
which crashes any genre that takes ZERO shared cadences -- a through-composed
prelude whose only close is internal to its own body (the fortspinnung tour's own
PAC), so ``plan_spine`` returns ``[]``. Falsifiable: revert the guard and this test
raises ``ValueError('max() iterable argument is empty')`` (and compose_fortspinnung
crashes on the same line).
"""
from fractions import Fraction

from common.domain import Note
from common.testing.dto_builders import a_brief, a_plan, a_scoring
from driver_cadence_reseat import reseat_cadence_seams
from tracer import NULL_TRACER


def check_reseat_is_a_noop_when_there_is_no_shared_cadence() -> None:
    """A plan with no shared cadence has no final stamp to finalise: reseat returns
    without touching ``all_notes`` -- and without the empty-``max()`` crash."""
    plan = a_plan(cadences=[])
    notes: list[Note] = [
        Note(pitch=60, onset=Fraction(0), duration=Fraction(1), voice=0, degree=1),
        Note(pitch=64, onset=Fraction(1), duration=Fraction(1), voice=1, degree=3),
    ]
    before: list[Note] = list(notes)
    reseat_cadence_seams(
        plan=plan, brief=a_brief(), scoring=a_scoring(),
        all_notes=notes, tracer=NULL_TRACER,
    )
    assert notes == before, (
        "reseat_cadence_seams must be a no-op when the plan carries no shared "
        "cadence (a zero-cadence genre has no final stamp to finalise)"
    )
