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
reach the boundary. The second is killed by sizing the count against `_max_planned`, the
advance (two spans for a generic augment repetition, one otherwise --
`render_repetition_store._finalise_repetition`), so the statements always fit.

It must never UNDER-charge, because a count sized against an under-charging bound overruns
again. And it must not OVER-charge either: whatever it charges that the render never draws
becomes the run-on, and a run-on of a bar or more loops a three-degree cell (`literal_repeat`,
#0413's mechanism). A two-voice texture is the case: every non-prep repetition is carried by a
certified carrier in ONE span whatever its transform, so an augment scheduled there was charged
two and heard almost never. The schedule therefore names only what its path SOUNDS
(`admitted_transforms`): a carrier texture schedules no augment, and the charge is exact.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_duration import RUN_ON_MIN
from common.domain import LINK_DEVICE, PairedSkeleton, Scoring
from common.testing.dto_builders import a_instrument, a_scoring
from episode.episode_planner_build import _fill_schedule
from episode.episode_planner_schedule import (
    _max_planned,
    _statement_span,
    admitted_transforms,
)
from episode.rhythm_transform import TransformSpec, load_transforms

_METRE: tuple[int, int] = (4, 4)
# A nine-bar same-key link in 4/4 -- the first link W1's layout settle gives a duetto (bars 4-12).
_GAP: Fraction = Fraction(9)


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


def _three_voices() -> Scoring:
    """A three-voice harpsichord: no certified carrier takes its repetitions."""
    return a_scoring(
        assignments={
            0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
            1: a_instrument(name="mid", sounding_low=41, sounding_high=77),
            2: a_instrument(name="lh", sounding_low=29, sounding_high=65),
        },
        preferences={0: "high", 1: "mid", 2: "low"},
    )


def _fill(transforms: list[TransformSpec]) -> tuple[int, tuple[str, ...]]:
    """(n_reps, transform_schedule) for the nine-bar link in the duetto's `extended` scope,
    at mid tension (no density preference), drawing only from *transforms*."""
    skeleton = _skeleton()
    n_reps, _frag, schedule = _fill_schedule(
        skeleton=skeleton, available=_GAP,
        statement_span=_statement_span(skeleton=skeleton, metre=_METRE),
        trans_interval=0, scope="extended", episode_tension=0.5, transforms=transforms,
        metre=_METRE, device=LINK_DEVICE, gap_start=4, gap_bars=9,
    )
    return n_reps, schedule


def _augments(schedule: tuple[str, ...]) -> list[str]:
    """The scheduled names whose transform TYPE is augment (`augment_head` included)."""
    kinds: dict[str, str] = {t.name: t.type for t in load_transforms()}
    return [name for name in schedule if kinds[name] == "augment"]


def check_the_fixture_overcharges_when_every_transform_is_admitted() -> None:
    """The precondition that makes the must-reject below bite: offered EVERY transform, this
    fill schedules augment and charges more than one span a statement. Were it not so, a
    carrier-texture schedule free of augment would prove nothing."""
    n_reps, schedule = _fill(load_transforms())
    span: Fraction = _statement_span(skeleton=_skeleton(), metre=_METRE)
    assert _augments(schedule), (
        f"the fixture must schedule augment when it is admitted, got {schedule}")
    assert _max_planned(
        skeleton=_skeleton(), transform_schedule=schedule, metre=_METRE,
    ) > n_reps * span, "the fixture must over-charge a carried advance when augment is admitted"


def check_a_carrier_texture_schedules_no_augment() -> None:
    """MUST-REJECT: a two-voice episode's repetitions are carried in one span whatever their
    transform, so its schedule may not name an augment it would be charged two spans for."""
    admitted = admitted_transforms(transforms=load_transforms(), scoring=a_scoring())
    assert all(t.type != "augment" for t in admitted), (
        f"a carrier texture admitted {[t.name for t in admitted if t.type == 'augment']}")
    _n_reps, schedule = _fill(admitted)
    assert not _augments(schedule), (
        f"a two-voice schedule named augment: {_augments(schedule)} in {schedule}")


def check_a_carrier_texture_count_is_what_the_carrier_advances() -> None:
    """The count is sized against exactly what the carrier path advances -- one span a
    statement -- so the run-on is the sub-span remainder the floor leaves, never a bar."""
    n_reps, schedule = _fill(
        admitted_transforms(transforms=load_transforms(), scoring=a_scoring()))
    span: Fraction = _statement_span(skeleton=_skeleton(), metre=_METRE)
    assert _max_planned(
        skeleton=_skeleton(), transform_schedule=schedule, metre=_METRE,
    ) == n_reps * span, "a carrier texture's charge must equal the carried advance"
    assert _GAP - n_reps * span < span, (
        f"{n_reps} statements of {span} leave a run-on of {_GAP - n_reps * span}, "
        f"a whole statement or more")


def check_a_thicker_texture_still_admits_augment() -> None:
    """MUST-PASS: where no carrier takes the repetition the transform path SOUNDS the augment,
    so it stays admitted and is still charged two spans."""
    admitted = admitted_transforms(transforms=load_transforms(), scoring=_three_voices())
    assert any(t.type == "augment" for t in admitted), "a three-voice texture lost augment"
    n_reps, schedule = _fill(admitted)
    span: Fraction = _statement_span(skeleton=_skeleton(), metre=_METRE)
    assert _augments(schedule), f"a three-voice extended fill scheduled no augment: {schedule}"
    assert _max_planned(
        skeleton=_skeleton(), transform_schedule=schedule, metre=_METRE,
    ) == (n_reps + len(_augments(schedule))) * span, "a sounded augment is charged two spans"


def check_a_run_on_is_never_a_sliver() -> None:
    """MUST-REJECT the sliver: the gap holds three statements and a SIXTEENTH -- a run-on no
    directed path fits (invention C/1019, a #0500 overhang of 7/16 against half-bar statements).
    The count hands one statement back, so the run-on is a statement and a sixteenth long."""
    skeleton = _skeleton()
    span: Fraction = _statement_span(skeleton=skeleton, metre=_METRE)
    available: Fraction = 3 * span + Fraction(1, 16)
    n_reps, _frag, schedule = _fill_schedule(
        skeleton=skeleton, available=available, statement_span=span, trans_interval=0,
        scope="extended", episode_tension=0.5,
        transforms=admitted_transforms(transforms=load_transforms(), scoring=a_scoring()),
        metre=_METRE, device=LINK_DEVICE, gap_start=4, gap_bars=2)
    run_on: Fraction = available - _max_planned(
        skeleton=skeleton, transform_schedule=schedule, metre=_METRE)
    assert n_reps == 2, n_reps
    assert run_on == 0 or run_on >= RUN_ON_MIN, run_on
