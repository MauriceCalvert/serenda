"""The body length is FLOORED by the spans the model must carry (the imported-subject defect).

`_resolve_body_length` draws from a mined per-genre distribution that knows neither the subject's
length nor the key-arrival count, while the exposition alone costs `voice_count x subject_bars`
and every key area costs a statement plus the shortest renderable episode. Invisible while every
invention subject was 1-2 bars; fatal at 4, where an imported subject drew a body its own journey
could not be allocated over.

Nothing here is extracted from a composed piece (E008): the floor is read off `journey_bounds` --
the ONE authority on the imitative model's span arithmetic -- and the fixtures it must reject are
journeys one bar short of it.

The far point's area also reserves the pile the exhibition ledger owes there (the O3 fix,
2026-09-23): sinfonia C/1's body sat on a floor that paid every area the same, its far point got
three bars against a four-bar pile opener, and the development draw refused all 64 walks.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction

import pytest

from common.constants import DOMINANT_PREP_BARS_FINAL, MIN_EPISODE_BARS
from common.domain import GROUND_DEVICE, GeneratedSubjectPair, ResolvedBrief
from common.testing.dto_builders import a_cadence_spec, a_pair
from composition_model.base import CompositionModel
from composition_model.imitative import ImitativeModel
from planner.development_draw import DevelopmentDraw, draw_development, pile_opener
from planner.development_stations import far_point_bar, far_point_index
from planner.development_tiler import lay_out, segments_of
from planner.development_walk import affordable_devices, tileable_bars
from planner.entry_planner_spans import _recap_bar
from planner.exhibition_ledger import ledger_for
from planner.key_planner import allocate_key_bars, merged_keys
from planner.key_planner_arrival_jitter import minimum_total_bars
from planner.pile_waves import pile_waves
from tests.formal_planner_fixtures import make_brief

# The imported 4-bar subject's own brief: three arrivals over a 4-bar statement in two voices.
_FOUR_BAR: dict = dict(
    subject_length_bars=4, subject_key_path=["Dm", "Am", "F", "Dm"], voice_count=2)
# A pair certifying no stretto: its ledger owes the far point nothing, so the reservation is the
# uniform one and every number the 4-bar fixtures state is the pre-O3 arithmetic, unchanged.
_NO_PILE: GeneratedSubjectPair = a_pair()
# The room one area must hold for the walk's shortest sequence panel (S4g.2): the 4-bar statement and
# the inventions slice's shortest sequence run at or above the episode floor, 3.
_SEQUENCE_PANEL_FOUR_BAR: int = 4 + 3
_SEQUENCE_PANEL_ONE_BAR: int = 1 + 3


def _without_room(bounds: dict) -> dict:
    """The CLAMP's bounds: the model's less the room the conditioned draw reserves (S4g.2), which
    moves no arrival and is tested on its own (`key_planner_arrival_redraw_test`), and the rigid-run
    condition and its one bar of floor slack (`key_planner_rigid_run_test`)."""
    return {key: value for key, value in bounds.items()
            if key not in ("any_area_extra_bars", "rigid_gap_bars", "rigid_run_gaps")}


# The one bar a journey with two or more arrivals owes so a run of rigid gaps can break.
_RIGID_SLACK: int = 1


def check_the_no_pile_pair_owes_the_far_point_nothing() -> None:
    """The premise every uniform-reservation fixture below rests on, stated so it can fail."""
    assert ledger_for(brief=make_brief(**_FOUR_BAR), pair=_NO_PILE).pile_floor() == 1


def check_the_floor_reserves_exposition_every_area_and_the_tonic_return() -> None:
    """The arithmetic in bars, so the number is falsifiable rather than a restatement of the
    code. Dm-Am-F-Dm over a 4-bar subject in two voices: the exposition states it twice (8), the
    development then needs a statement and an episode before the first arrival (6) and one for
    each of Am and F (6+6), and the tonic return carries its statement, its link, the peroration
    and the dominant preparation (4+2+4+2) -- and, once, the room one area holds for the shortest
    sequence panel past its ground (S4g.2: the statement and the inventions' shortest run, 4+3)."""
    brief = make_brief(**_FOUR_BAR)
    assert ImitativeModel().minimum_body_bars(brief=brief, pair=_NO_PILE) == (
        (2 * 4)
        + 3 * (4 + MIN_EPISODE_BARS)
        + (2 * 4) + MIN_EPISODE_BARS + DOMINANT_PREP_BARS_FINAL
        + _SEQUENCE_PANEL_FOUR_BAR + _RIGID_SLACK)


def check_the_floor_is_the_bounds_the_journey_is_actually_clamped_by() -> None:
    """The floor and the arrival clamp are the same inequality, so a body AT the clamp's floor
    allocates and a body one bar under it refuses -- the falsifier the whole change rests on. The
    clamp's floor is the model's less the room the conditioned draw adds (S4g.2), which is held to
    its own inequality: one bar under the model's floor, no draw leaves an area the room."""
    brief = make_brief(**_FOUR_BAR)
    model = ImitativeModel()
    bounds: dict = model.journey_bounds(brief=brief, pair=_NO_PILE)
    floor: int = model.minimum_body_bars(brief=brief, pair=_NO_PILE) - _SEQUENCE_PANEL_FOUR_BAR - _RIGID_SLACK
    journey = allocate_key_bars(
        keys=brief.subject_key_path, total_bars=floor, jitter_rng=random.Random(1),
        **_without_room(bounds))
    assert [bar for bar, _key in journey] == [1, 15, 21, 27]
    with pytest.raises(AssertionError, match="no legal arrival bar"):
        allocate_key_bars(
            keys=brief.subject_key_path, total_bars=floor - 1, jitter_rng=random.Random(1),
            **_without_room(bounds))
    with pytest.raises(AssertionError, match="no key area held 7 bars past its own bound"):
        allocate_key_bars(
            keys=brief.subject_key_path, total_bars=floor + _SEQUENCE_PANEL_FOUR_BAR - 1,
            jitter_rng=random.Random(1), **bounds)


def check_at_the_floor_every_development_segment_can_state_the_subject() -> None:
    """The development is cut at its arrivals and each segment must hold a statement plus an
    episode (`development_tiler`). At the floor the first segment -- exposition end to first
    arrival -- is exactly that long, which is what `first_arrival_min_bar` is for: a first
    arrival any earlier leaves a segment no block fits in, whatever the body's length."""
    brief = make_brief(**_FOUR_BAR)
    model = ImitativeModel()
    bounds = model.journey_bounds(brief=brief, pair=_NO_PILE)
    journey = allocate_key_bars(
        keys=brief.subject_key_path, total_bars=model.minimum_body_bars(brief=brief, pair=_NO_PILE),
        jitter_rng=random.Random(1), **bounds)
    dev_start: int = 1 + brief.voice_count * brief.subject_length_bars
    bars: list[int] = [bar for bar, _key in journey]
    assert bars[1] - dev_start >= bounds["min_area_bars"]
    assert all(b - a >= bounds["min_area_bars"] for a, b in zip(bars[1:], bars[2:]))


def check_a_model_that_reserves_nothing_leaves_its_drawn_length_alone() -> None:
    """The base returns 0, so flooring by it is the identity for every non-imitative model."""
    assert CompositionModel.minimum_body_bars(
        ImitativeModel(), brief=make_brief(), pair=None) == 0


def check_the_floor_does_not_bind_on_the_subjects_the_repertoire_composes() -> None:
    """A 1- or 2-bar subject's floor sits far under any drawn body, so this change cannot move
    an existing piece -- it only refuses a length that was never composable."""
    for subject_bars in (1, 2):
        brief = make_brief(subject_length_bars=subject_bars)
        assert ImitativeModel().minimum_body_bars(brief=brief, pair=_NO_PILE) < 30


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


# ---------------------------------------------------------------------------
# The far point's area reserves the pile the ledger owes (the O3 fix, 2026-09-23)
# ---------------------------------------------------------------------------

# Sinfonia C/1's shape: three voices, a 1-bar subject, an octave-answer exposition and the route
# G-Am-Em home, continuous flow. The far point is Em, four fifths from C.
_SINFONIA: dict = dict(
    subject_length_bars=1, voice_count=3, inversion_distances=[7, 7], answer_interval=8,
    subject_key_path=["C", "C", "G", "Am", "Em", "C"], continuous_flow=True, seed=1)
# The O3 fault's journey: the uniform floor, every arrival clamped one area apart.
_UNIFORM_BODY: int = 21


def _piling_pair() -> GeneratedSubjectPair:
    """A 1-bar pair certifying two self-stretto offsets: the best is kept for the peroration and
    the other stacks at the far point, so the ledger's pile floor is 2 -- the arrival statement
    and one stretto -- exactly the drawn subject's in the O3 refusal."""
    return dataclasses.replace(
        a_pair(), stretto_offset=None,
        stretto_offsets=((Fraction(1, 4), 0.60, 0.70), (Fraction(3, 16), 0.81, 0.91)))


def _allocate(*, brief: ResolvedBrief, body: int, bounds: dict, seed: int) -> list[tuple[int, str]]:
    return allocate_key_bars(
        keys=brief.subject_key_path, total_bars=body, jitter_rng=random.Random(seed), **bounds)


def _development(
    *, brief: ResolvedBrief, journey: list[tuple[int, str]], body: int,
) -> tuple[list[range], int | None, int]:
    """The development's key areas, its far point and its recap bar, read off the journey exactly
    as `build_spans` reads them: the final cadence planned at the body's last bar and appended
    past it, the recap from `_recap_bar`, the span cut at every arrival inside it."""
    final = a_cadence_spec(bar=body + 2, bars=2)
    recap: int = _recap_bar(cadences=[final], key_journey=journey, entry_bars=1)
    dev_start: int = 1 + brief.voice_count * brief.subject_length_bars
    span: range = range(dev_start, recap)
    areas: list[range] = segments_of(
        first_bar=dev_start, last_bar=recap - 1,
        boundaries=frozenset(bar for bar, _key in journey if bar in span))
    return areas, far_point_bar(key_journey=journey, span=span), recap


def check_the_far_point_is_the_same_arrival_by_index_and_by_bar() -> None:
    """ONE rule: the reservation finds the far point on the bare key path, the draw on the barred
    journey, and the two name the same arrival -- Em, the fourth of the merged keys."""
    brief = make_brief(**_SINFONIA)
    keys: list[str] = merged_keys(keys=brief.subject_key_path)
    journey = [(1, "C"), (7, "G"), (10, "Am"), (13, "Em"), (17, "C")]
    assert keys == [key for _bar, key in journey]
    assert far_point_index(keys=keys) == 3
    assert far_point_bar(key_journey=journey, span=range(4, 20)) == 13


def check_the_far_point_area_holds_the_pile_the_ledger_owes() -> None:
    """The arithmetic in bars: the exposition states the subject three times (3), the home area and
    the G and Am areas are a statement and an episode each (3 x 3), the Em area holds the pile's two
    entries and an episode (4), and the tonic return its statement, link, peroration and dominant
    preparation (1+2+1+2). 22, where the uniform reservation said 21. At that floor the journey is
    forced whatever the jitter draws, and the far point's area is exactly the pile's opener."""
    brief = make_brief(**_SINFONIA)
    pair: GeneratedSubjectPair = _piling_pair()
    model = ImitativeModel()
    assert ledger_for(brief=brief, pair=pair).pile_floor() == 2
    opener: int = pile_opener(
        waves=pile_waves(ledger=ledger_for(brief=brief, pair=pair), pair=pair, entry_bars=1),
        entry_bars=1)
    assert opener == 2 * 1 + MIN_EPISODE_BARS
    bounds = _without_room(model.journey_bounds(brief=brief, pair=pair))
    floor: int = minimum_total_bars(arrivals=4, **bounds)
    assert floor == (
        3 * 1 + 3 * (1 + MIN_EPISODE_BARS) + opener
        + (2 * 1 + MIN_EPISODE_BARS + DOMINANT_PREP_BARS_FINAL)) == _UNIFORM_BODY + 1
    # The model's floor adds, once, the room one area holds for the shortest sequence panel (S4g.2).
    assert model.minimum_body_bars(brief=brief, pair=pair) == floor + _SEQUENCE_PANEL_ONE_BAR + _RIGID_SLACK
    for seed in range(8):
        journey = _allocate(brief=brief, body=floor, bounds=bounds, seed=seed)
        assert journey == [(1, "C"), (7, "G"), (10, "Am"), (13, "Em"), (17, "C")]
    # Above the floor the jitter moves the arrivals, and the far point's area never drops under the
    # pile's opener: the clamp and the floor are the same inequality.
    for body in range(floor, floor + 12):
        for seed in range(8):
            bars = [bar for bar, _key in _allocate(brief=brief, body=body, bounds=bounds, seed=seed)]
            assert bars[4] - bars[3] >= opener, (body, seed, bars)


def check_a_uniform_reservation_is_refused() -> None:
    """MUST-REJECT. The reservation before the fix paid every area the same, so its floor was 21
    and it clamped the far point's area to three bars: C@1 G@7 Am@10 Em@13 C@16. The development
    draw's fit check refuses that area for EVERY walk -- a walk of the ground alone, the least any
    walk asks, already needs the pile's four -- and the fixed reservation refuses that body."""
    brief = make_brief(**_SINFONIA)
    pair: GeneratedSubjectPair = _piling_pair()
    bounds = ImitativeModel().journey_bounds(brief=brief, pair=pair)
    uniform: dict = {key: value for key, value in _without_room(bounds).items()
                     if key != "area_extra_bars"}
    assert minimum_total_bars(arrivals=4, **uniform) == _UNIFORM_BODY
    journey = _allocate(brief=brief, body=_UNIFORM_BODY, bounds=uniform, seed=1)
    assert [bar for bar, _key in journey] == [1, 7, 10, 13, 16]
    areas, far, _recap = _development(brief=brief, journey=journey, body=_UNIFORM_BODY)
    assert [len(area) for area in areas] == [3, 3, 3, 3, 3] and far == 13
    assert lay_out(
        segments=areas, devices=(GROUND_DEVICE,), panel_bars=(0,), quotas=[0] * len(areas),
        minimum=1 + MIN_EPISODE_BARS, far_point=far,
        pile_opener=pile_opener(waves=pile_waves(
            ledger=ledger_for(brief=brief, pair=pair), pair=pair, entry_bars=1),
            entry_bars=1)) is None
    with pytest.raises(AssertionError, match="no legal arrival bar"):
        _allocate(brief=brief, body=_UNIFORM_BODY, bounds=bounds, seed=1)


@pytest.mark.parametrize("extras", [{0: 1}, {5: 1}, {3: -1}])
def check_an_extra_on_no_real_area_is_refused(extras: dict[int, int]) -> None:
    """MUST-REJECT. Four arrivals open areas 1..4; area 0 is the opening tonic's, which
    `first_arrival_min_bar` bounds, and a reservation cannot be negative. Both the floor and the
    clamp refuse, so neither can silently drop a bar the model meant to reserve."""
    with pytest.raises(AssertionError, match="must each name a key area 1..4"):
        minimum_total_bars(arrivals=4, area_extra_bars=extras)
    with pytest.raises(AssertionError, match="must each name a key area 1..4"):
        allocate_key_bars(
            keys=["C", "G", "Am", "Em", "C"], total_bars=40, jitter_rng=random.Random(1),
            area_extra_bars=extras)


def check_a_reservation_with_no_extras_is_the_uniform_one() -> None:
    """Byte-neutral for every journey that names no extra: the default, and an explicit zero,
    reproduce the uniform floor and the uniform clamp arrival for arrival."""
    uniform: int = minimum_total_bars(arrivals=4, min_area_bars=3, last_area_min_bars=6,
                                      first_arrival_min_bar=7)
    assert uniform == minimum_total_bars(
        arrivals=4, min_area_bars=3, last_area_min_bars=6, first_arrival_min_bar=7,
        area_extra_bars={3: 0})
    for seed in range(8):
        assert allocate_key_bars(
            keys=["C", "G", "Am", "Em", "C"], total_bars=30, jitter_rng=random.Random(seed),
            min_area_bars=3, last_area_min_bars=6, first_arrival_min_bar=7) == allocate_key_bars(
            keys=["C", "G", "Am", "Em", "C"], total_bars=30, jitter_rng=random.Random(seed),
            min_area_bars=3, last_area_min_bars=6, first_arrival_min_bar=7,
            area_extra_bars={3: 0})


def check_the_floored_journey_is_drawable() -> None:
    """The fixed floor's geometry -- development areas of 3, 3, 3, 4 and 3 bars, the four at the far
    point -- is one the conditioned draw accepts, with the pile the ledger owes seated there."""
    brief = make_brief(**_SINFONIA)
    pair: GeneratedSubjectPair = _piling_pair()
    bounds: dict = _without_room(ImitativeModel().journey_bounds(brief=brief, pair=pair))
    body: int = minimum_total_bars(arrivals=4, **bounds)
    journey = _allocate(brief=brief, body=body, bounds=bounds, seed=brief.seed)
    areas, far, recap = _development(brief=brief, journey=journey, body=body)
    assert [len(area) for area in areas] == [3, 3, 3, 4, 3] and far == 13
    ledger = ledger_for(brief=brief, pair=pair)
    draw: DevelopmentDraw = draw_development(
        brief=brief, entry_bars=1, key_journey=journey, dev_start=4, recap_bar=recap,
        ledger=ledger, waves=pile_waves(ledger=ledger, pair=pair, entry_bars=1),
        cadence_bars=frozenset())
    assert draw.pile_size >= ledger.pile_floor()
    assert any(start == far for start, _bars, _device in draw.blocks)


def check_a_home_only_journey_reserves_no_rigid_run_and_reads_no_slice() -> None:
    """A canon names no device_grammar slice and has no arrival: the floor is the exposition and
    the tonic return, with no ruler consulted -- the failure was an assert on the missing
    `data/mined/entry_spacing.yaml` for the '' slice."""
    brief = make_brief(subject_length_bars=2, subject_key_path=["C"], voice_count=2, device_grammar="")
    bounds = ImitativeModel().journey_bounds(brief=brief, pair=_NO_PILE)
    assert bounds["rigid_run_gaps"] == 0
    assert ImitativeModel().minimum_body_bars(brief=brief, pair=_NO_PILE) > 0
