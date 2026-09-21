# Degree convention: 1-based. Duration convention: whole-note units.
"""The middle section always ends with a free run-on, and the statements never overrun (#0499).

Operator ruling: "THE MIDDLE SECTION ALWAYS ENDS WITH A FREE RUN-ON that soaks up whatever
the repeats leave over. The hard failure class disappears with it." The class had two signs
and both came from one root -- the plan counts RAW statement spans while the renderer
advances by what each repetition's PATH realised:

* UNDERFILL, the assert this finding was filed on: the last statement does not reach the
  episode's end, and the renderer refuses rather than pad the remainder with dead filler;
* OVERRUN: a repetition opens at or past the episode's end with no span to render in.

The run-on kills the first by construction -- with a tail, no statement is ever asked to
reach the boundary. The second is killed by sizing the count against `_max_planned`, an
UPPER bound on the advance (two spans for a generic augment repetition, one otherwise --
`render_repetition_store._finalise_repetition`), so the statements always fit.

The bound is the load-bearing claim and it is what is tested: it must never UNDER-charge,
because a count sized against an under-charging bound overruns again.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PairedSkeleton
from episode.episode_planner_schedule import _max_planned, _statement_span

_METRE: tuple[int, int] = (4, 4)


def _skeleton() -> PairedSkeleton:
    """A four-sixteenth upper line over one half-note lower one; span rounds to a beat."""
    return PairedSkeleton(
        upper_degrees=(1, 2, 3, 4),
        upper_durations=(Fraction(1, 16),) * 4,
        upper_pitch_levels=(0, 1, 2, 3),
        lower_degrees=(1, 5),
        lower_durations=(Fraction(1, 8), Fraction(1, 8)),
        lower_pitch_levels=(0, -3),
        total_duration=Fraction(1, 4),
        source="kopfmotiv",
        lower_onset_offset=Fraction(0),
    )


def check_plain_statements_are_charged_one_span_each() -> None:
    """No augment: the bound is exactly the realised advance, one span a statement."""
    skeleton = _skeleton()
    span: Fraction = _statement_span(skeleton=skeleton, metre=_METRE)
    assert _max_planned(
        skeleton=skeleton, transform_schedule=("original", "diminish_two"), metre=_METRE,
    ) == 2 * span, "a plain schedule must be charged one span per statement"


def check_an_augment_is_charged_two_spans() -> None:
    """The generic path advances `statement_span * 2` under an augment, so the bound must
    charge two -- this is the under-charge that opened duetto C/1003's eighth statement
    past the end of a gap that was already full."""
    skeleton = _skeleton()
    span: Fraction = _statement_span(skeleton=skeleton, metre=_METRE)
    assert _max_planned(
        skeleton=skeleton, transform_schedule=("original", "augment"), metre=_METRE,
    ) == 3 * span, "an augment statement must be charged two spans"


def check_augment_head_is_charged_like_augment() -> None:
    """`augment_head` carries `type: augment` in `rhythm_transforms.yaml`, so the renderer
    doubles for it too; a name test that missed it would under-charge and overrun."""
    skeleton = _skeleton()
    span: Fraction = _statement_span(skeleton=skeleton, metre=_METRE)
    assert _max_planned(
        skeleton=skeleton, transform_schedule=("augment_head",), metre=_METRE,
    ) == 2 * span, "augment_head must be charged two spans, like augment"


def check_the_bound_never_undercharges_a_mixed_schedule() -> None:
    """The whole contract in one line: over any schedule the bound is at least what the
    renderer can advance, so a count that fits inside the bound cannot overrun."""
    skeleton = _skeleton()
    span: Fraction = _statement_span(skeleton=skeleton, metre=_METRE)
    schedule: tuple[str, ...] = (
        "original", "augment", "diminish_one", "augment_head", "diminish_aggressive")
    realised: Fraction = sum(
        (span * 2 if name.startswith("augment") else span for name in schedule),
        Fraction(0))
    assert _max_planned(
        skeleton=skeleton, transform_schedule=schedule, metre=_METRE,
    ) >= realised, "the bound must never be less than the renderer's own advance"
