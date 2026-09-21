# Degree convention: 1-based. Duration convention: whole-note units.
"""The transform schedule's variety ledger is over RHYTHMS, not names (#0413).

A transform NAME is not a rhythm. Every diminish in `data/episode/rhythm_transforms.yaml`
declines to subdivide a note already shorter than its `min_input_duration` (1/8 or 1/4), so
on a fragment that is all sixteenths EVERY diminish is the identity. A ledger that records
names then reports variety that is not there: four differently-named transforms, one grid,
four note-for-note identical bars -- which is `literal_repeat`, an ERROR.

`statement_rhythm` is the unit that makes the ledger honest: what one repetition of a given
number of skeleton notes under a given transform actually sounds as.

What is NOT tested here, because it was measured and REFUTED in the same session: cutting
the repetition count when the statements would be identical anyway. It does not remove the
loop, it moves it into the directed run-on, which over a bar or more has nowhere to aim and
oscillates a three-note cell instead (duetto C seeds 1002/1003/1004: 0 errors -> 3, 2, 2).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PairedSkeleton
from episode.episode_planner_build import _build_transform_schedule, statement_rhythm
from episode.rhythm_transform import load_transforms


def _all_sixteenths() -> PairedSkeleton:
    """The fragment #0413 was filed on: subject notes all at a sixteenth, so no diminish
    in the table can subdivide any of them."""
    return PairedSkeleton(
        upper_degrees=(1, 2, 3, 4),
        upper_durations=(Fraction(1, 16),) * 4,
        upper_pitch_levels=(0, 1, 2, 3),
        lower_degrees=(1, 5),
        lower_durations=(Fraction(1, 8), Fraction(1, 8)),
        lower_pitch_levels=(0, -3),
        total_duration=Fraction(1, 4),
        source="fortspinnung",
        lower_onset_offset=Fraction(0),
    )


def _with_quarters() -> PairedSkeleton:
    """A fragment a diminish CAN act on: quarters are above every `min_input_duration`."""
    return PairedSkeleton(
        upper_degrees=(1, 2, 3, 4),
        upper_durations=(Fraction(1, 4),) * 4,
        upper_pitch_levels=(0, 1, 2, 3),
        lower_degrees=(1, 5),
        lower_durations=(Fraction(1, 2), Fraction(1, 2)),
        lower_pitch_levels=(0, -3),
        total_duration=Fraction(1),
        source="fortspinnung",
        lower_onset_offset=Fraction(0),
    )


def check_every_diminish_is_the_identity_on_an_all_sixteenth_fragment() -> None:
    """The premise, stated as a fixture: differently-named transforms, one rhythm. If this
    ever fails the ledger below is solving a problem that no longer exists."""
    skeleton = _all_sixteenths()
    rhythms = {
        statement_rhythm(skeleton=skeleton, n_notes=4, transform=t)
        for t in load_transforms() if t.type == "diminish"
    }
    assert len(rhythms) == 1, (
        f"on an all-sixteenth fragment every diminish must be the identity, got "
        f"{len(rhythms)} distinct grids")


def check_a_transform_that_acts_gives_its_own_rhythm() -> None:
    """The mirror fixture: on quarters the diminishes really do differ, so the ledger must
    NOT collapse them -- it is a ledger of rhythms, not a ban on diminishing twice."""
    skeleton = _with_quarters()
    rhythms = {
        statement_rhythm(skeleton=skeleton, n_notes=4, transform=t)
        for t in load_transforms() if t.type == "diminish"
    }
    assert len(rhythms) > 1, (
        "on quarters the diminishes must give more than one grid, or this fragment "
        "cannot tell a rhythm ledger from a name ledger")


def check_the_schedule_varies_the_rhythm_where_it_can() -> None:
    """Six statements on a fragment the diminishes CAN act on: consecutive statements must
    not spell the same realised rhythm, which is what a name-only ledger allowed whenever
    two names happened to give one grid."""
    skeleton = _with_quarters()
    frag: tuple[int, ...] = (4,) * 6
    names = _build_transform_schedule(
        skeleton=skeleton, frag_schedule=frag, n_reps=6, scope="medium",
        episode_tension=0.5, transforms=load_transforms(),
    )
    by_name = {t.name: t for t in load_transforms()}
    grids = [
        statement_rhythm(skeleton=skeleton, n_notes=n, transform=by_name[name])
        for n, name in zip(frag, names)
    ]
    repeats = [i for i in range(1, len(grids)) if grids[i] == grids[i - 1]]
    assert not repeats, (
        f"consecutive statements must not realise the same rhythm; repeats at {repeats} "
        f"for schedule {list(names)}")


def check_the_schedule_still_terminates_when_nothing_can_vary() -> None:
    """The degenerate case must not hang or throw: where the admissible set collapses to
    one rhythm there IS no fresh one, the round simply ends every time, and the schedule
    is still produced (the count is not the lever -- see the module docstring)."""
    skeleton = _all_sixteenths()
    names = _build_transform_schedule(
        skeleton=skeleton, frag_schedule=(4,) * 5, n_reps=5, scope="medium",
        episode_tension=0.5, transforms=load_transforms(),
    )
    assert len(names) == 5, f"one name per repetition is owed, got {names}"
