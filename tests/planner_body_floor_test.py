"""The body length is FLOORED by the spans the model must carry (the imported-subject defect).

`_resolve_body_length` draws from a mined per-genre distribution that knows neither the subject's
length nor the key-arrival count, while the exposition alone costs `voice_count x subject_bars`
and every key area costs a statement plus the shortest renderable episode. Invisible while every
invention subject was 1-2 bars; fatal at 4, where an imported subject drew a body its own journey
could not be allocated over.

Nothing here is extracted from a composed piece (E008): the floor is read off `journey_bounds` --
the ONE authority on the imitative model's span arithmetic -- and the fixtures it must reject are
journeys one bar short of it.
"""
from __future__ import annotations

import random

import pytest

from common.constants import DOMINANT_PREP_BARS_FINAL, MIN_EPISODE_BARS
from composition_model.base import CompositionModel
from composition_model.imitative import ImitativeModel
from planner.development_walk import affordable_devices, tileable_bars
from planner.key_planner import allocate_key_bars
from tests.formal_planner_fixtures import make_brief

# The imported 4-bar subject's own brief: three arrivals over a 4-bar statement in two voices.
_FOUR_BAR: dict = dict(
    subject_length_bars=4, subject_key_path=["Dm", "Am", "F", "Dm"], voice_count=2)


def check_the_floor_reserves_exposition_every_area_and_the_tonic_return() -> None:
    """The arithmetic in bars, so the number is falsifiable rather than a restatement of the
    code. Dm-Am-F-Dm over a 4-bar subject in two voices: the exposition states it twice (8), the
    development then needs a statement and an episode before the first arrival (6) and one for
    each of Am and F (6+6), and the tonic return carries its statement, its link, the peroration
    and the dominant preparation (4+2+4+2)."""
    brief = make_brief(**_FOUR_BAR)
    assert ImitativeModel().minimum_body_bars(brief=brief) == (
        (2 * 4)
        + 3 * (4 + MIN_EPISODE_BARS)
        + (2 * 4) + MIN_EPISODE_BARS + DOMINANT_PREP_BARS_FINAL)


def check_the_floor_is_the_bounds_the_journey_is_actually_clamped_by() -> None:
    """The floor and the arrival clamp are the same inequality, so a body AT the floor allocates
    and a body one bar under it refuses -- the falsifier the whole change rests on."""
    brief = make_brief(**_FOUR_BAR)
    model = ImitativeModel()
    floor: int = model.minimum_body_bars(brief=brief)
    journey = allocate_key_bars(
        keys=brief.subject_key_path, total_bars=floor, jitter_rng=random.Random(1),
        **model.journey_bounds(brief=brief))
    assert [bar for bar, _key in journey] == [1, 15, 21, 27]
    with pytest.raises(AssertionError, match="no legal arrival bar"):
        allocate_key_bars(
            keys=brief.subject_key_path, total_bars=floor - 1, jitter_rng=random.Random(1),
            **model.journey_bounds(brief=brief))


def check_at_the_floor_every_development_segment_can_state_the_subject() -> None:
    """The development is cut at its arrivals and each segment must hold a statement plus an
    episode (`development_tiler`). At the floor the first segment -- exposition end to first
    arrival -- is exactly that long, which is what `first_arrival_min_bar` is for: a first
    arrival any earlier leaves a segment no block fits in, whatever the body's length."""
    brief = make_brief(**_FOUR_BAR)
    model = ImitativeModel()
    bounds: dict[str, int] = model.journey_bounds(brief=brief)
    journey = allocate_key_bars(
        keys=brief.subject_key_path, total_bars=model.minimum_body_bars(brief=brief),
        jitter_rng=random.Random(1), **bounds)
    dev_start: int = 1 + brief.voice_count * brief.subject_length_bars
    bars: list[int] = [bar for bar, _key in journey]
    assert bars[1] - dev_start >= bounds["min_area_bars"]
    assert all(b - a >= bounds["min_area_bars"] for a, b in zip(bars[1:], bars[2:]))


def check_a_model_that_reserves_nothing_leaves_its_drawn_length_alone() -> None:
    """The base returns 0, so flooring by it is the identity for every non-imitative model."""
    assert CompositionModel.minimum_body_bars(
        ImitativeModel(), brief=make_brief()) == 0


def check_the_floor_does_not_bind_on_the_subjects_the_repertoire_composes() -> None:
    """A 1- or 2-bar subject's floor sits far under any drawn body, so this change cannot move
    an existing piece -- it only refuses a length that was never composable."""
    for subject_bars in (1, 2):
        brief = make_brief(subject_length_bars=subject_bars)
        assert ImitativeModel().minimum_body_bars(brief=brief) < 30


# ---------------------------------------------------------------------------
# The development's own two bounds (#0495): what the blocks GET, and how many they may be
# ---------------------------------------------------------------------------


def check_the_walk_is_sized_to_the_bars_the_blocks_get_not_the_span() -> None:
    """An interior cadence owns its bars, so the span and the tileable count differ. Before #0490
    every imitative genre was continuous-flow and they were equal, which is why the walk could be
    drawn against the raw span without anyone noticing."""
    assert tileable_bars(
        first_bar=9, last_bar=35, boundaries=frozenset({16, 23, 30}),
        cadence_bars=frozenset({22, 29})) == 25
    assert tileable_bars(
        first_bar=9, last_bar=35, boundaries=frozenset({16, 23, 30}),
        cadence_bars=frozenset()) == 27


def check_the_device_budget_is_what_the_span_can_lay_out_as_blocks() -> None:
    """25 tileable bars at 6 bars a block is 4 blocks; three of the four arrival segments must
    keep one for themselves, so the walk may carry ONE device. That is the 4-bar Scarborough
    subject, and it is why its development is all ground."""
    assert affordable_devices(tileable=25, segments=4, minimum=6) == 1
    # A 1-bar subject over the same journey: 9 blocks, budget 6 -- roughly twice what a walk of
    # the inventions grammar draws, so the cap never binds and no existing piece moves.
    assert affordable_devices(tileable=28, segments=4, minimum=3) == 6


def check_the_device_budget_never_falls_below_one() -> None:
    """A walk must carry its ground block; a budget of zero would refuse every draw rather than
    say what is wrong (L021 -- the span floor is `minimum_body_bars`' job, and it refuses there)."""
    assert affordable_devices(tileable=6, segments=4, minimum=6) == 1
