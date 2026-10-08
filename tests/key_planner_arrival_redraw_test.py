"""The conditioned arrival draw (toccata_implement.md S4g.2): SOME key area must hold
`any_area_extra_bars` past its own bound, the jitter drawn again on its own stream until one does.

Nothing here is read off a composed piece (E008): each expectation is the unconditioned draw's own
arithmetic, replayed on the same stream, or bars counted by hand.
"""
from __future__ import annotations

import random

import pytest

from common.constants import WALK_ATTEMPTS_MAX
from common.testing.dto_builders import a_pair
from composition_model.imitative import ImitativeModel
from planner.key_planner import allocate_key_bars
from planner.key_planner_arrival_jitter import area_rooms, minimum_total_bars
from tests.formal_planner_fixtures import make_brief

_KEYS: list[str] = ["C", "G", "Am", "Em", "C"]
_BOUNDS: dict = dict(min_area_bars=3, last_area_min_bars=6, first_arrival_min_bar=7)
_BODY: int = 30
_ROOM: int = 4
_SEEDS: range = range(48)


def _draws(*, seed: int) -> list[list[tuple[int, str]]]:
    """The UNCONDITIONED draws of one stream, in order: each call continues the same rng."""
    rng: random.Random = random.Random(seed)
    return [allocate_key_bars(keys=_KEYS, total_bars=_BODY, jitter_rng=rng, **_BOUNDS)
            for _draw in range(WALK_ATTEMPTS_MAX)]


def _holds(journey: list[tuple[int, str]]) -> bool:
    return max(area_rooms(journey=journey, total_bars=_BODY, **_BOUNDS)) >= _ROOM


def _conditioned(*, seed: int) -> list[tuple[int, str]]:
    return allocate_key_bars(keys=_KEYS, total_bars=_BODY, jitter_rng=random.Random(seed),
                             any_area_extra_bars=_ROOM, **_BOUNDS)


def check_the_rooms_are_each_area_past_its_own_bound() -> None:
    """By hand: the opening area past the first arrival's floor (9 - 9), a middle area past the
    uniform bound (13 - 9 - 4, 20 - 13 - 4) and its own extra (26 - 20 - 4 - 1), the tonic return
    past its own bound (33 - 26 - 6) -- the head the development tiles before the recap."""
    assert area_rooms(
        journey=[(1, "C"), (9, "G"), (13, "Am"), (20, "Em"), (26, "C")], total_bars=32,
        min_area_bars=4, last_area_min_bars=6, first_arrival_min_bar=9,
        area_extra_bars={3: 1}) == [0, 0, 3, 1, 1]


def check_a_first_draw_that_holds_the_room_is_unchanged() -> None:
    """Every seed whose unconditioned draw already has an area with the room comes out bar-for-bar
    the same: the condition reads the draw, it never moves it."""
    held: list[int] = [seed for seed in _SEEDS if _holds(_draws(seed=seed)[0])]
    assert held, "the fixture must exercise a first draw that holds the room"
    for seed in held:
        assert _conditioned(seed=seed) == _draws(seed=seed)[0], seed


def check_a_first_draw_without_the_room_is_drawn_again_on_the_same_stream() -> None:
    """Where the first draw leaves no area the room, the result is the FIRST later draw of the same
    stream that holds it -- not a moved arrival, not another stream."""
    redrawn: list[int] = [seed for seed in _SEEDS if not _holds(_draws(seed=seed)[0])]
    assert redrawn, "the fixture must exercise a first draw that lacks the room"
    for seed in redrawn:
        expected = next(journey for journey in _draws(seed=seed) if _holds(journey))
        got = _conditioned(seed=seed)
        assert got == expected and got != _draws(seed=seed)[0], seed


def check_the_floor_adds_the_room_once_and_only_with_arrivals() -> None:
    """A home-only journey has no development to seat a panel in; a journey with arrivals floors
    its body by the room once, whatever the number of areas."""
    assert minimum_total_bars(arrivals=0, any_area_extra_bars=_ROOM, **_BOUNDS) == (
        minimum_total_bars(arrivals=0, **_BOUNDS))
    for arrivals in (1, 4):
        assert minimum_total_bars(arrivals=arrivals, any_area_extra_bars=_ROOM, **_BOUNDS) == (
            minimum_total_bars(arrivals=arrivals, **_BOUNDS) + _ROOM)


def check_a_room_no_draw_can_hold_is_refused_past_the_cap() -> None:
    """MUST-REJECT. A 30-bar body has 9 bars of slack over these bounds, so no draw gives one area
    20; after `WALK_ATTEMPTS_MAX` draws the journey is refused, naming its areas -- never a journey
    returned without the room, never an arrival moved."""
    with pytest.raises(AssertionError, match="no key area held 20 bars past its own bound"):
        allocate_key_bars(keys=_KEYS, total_bars=_BODY, jitter_rng=random.Random(1),
                          any_area_extra_bars=20, **_BOUNDS)


def check_the_imitative_reservation_is_the_shortest_sequence_panel() -> None:
    """The invention fixture: a 2-bar subject, the inventions slice's shortest sequence run at or
    above the 2-bar episode floor is 3 (`D.sequence.down {3: 17, ...}`), so 2 + 3. A home-only
    journey (every canon) reserves none."""
    model = ImitativeModel()
    assert model.journey_bounds(brief=make_brief(), pair=a_pair())["any_area_extra_bars"] == 2 + 3
    assert model.journey_bounds(
        brief=make_brief(subject_key_path=["C", "C"]), pair=a_pair())["any_area_extra_bars"] == 0
