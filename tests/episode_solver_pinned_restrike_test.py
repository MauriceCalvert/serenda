"""The anti-stasis vetoes yield to a re-strike the skeleton itself pins, and only there (#0377).

Two adjacent HARD knots on one pitch level leave a voice a single candidate at each, so every
transition into the second is a re-strike: the solo line's HC1 and the pair solve's leader repeat
used to empty that column, refusing the repetition for stating its own subject (duetto C 1002,
1009, 1016, 1018, 1031). The pinned re-strike is now exempt from both, and from the R015 step-down
that follows a licensed repeat.

Falsifiable in both directions:

- HOLD fixtures (a pinned re-strike solves, keeping the pin) all returned None before the change;
  the three-equal-knots fixture also fails with the repeat exemption ALONE, because the R015
  step-down would then veto the third knot.
- MUST-REJECT fixtures prove nothing else was weakened: a re-strike reached through a FREE
  position, a re-strike onto a SOFTENED knot, and the step-down after a LICENSED (unpinned)
  repeat are all still vetoed.
"""
from fractions import Fraction

import pytest

from common.testing.service_builders import a_solver_config
from episode.episode_solver import (
    EpisodeKnot,
    ExistingVoiceGrid,
    PairVoiceInput,
    SolverResult,
    solve_episode_pair,
    solve_episode_voice,
)
from episode.solver_infeasibility import SolveDeath
from episode.solver_pinning import pinned_restrike_mask, softened_knots
from episode.solver_types import GridPosition

_METRE: tuple[int, int] = (4, 4)
_BAND: int = 7   # a diatonic octave either side of the opening, wide enough for every knot below
_QUARTERS: list[tuple[Fraction, Fraction]] = [
    (Fraction(0), Fraction(1, 4)), (Fraction(1, 4), Fraction(1, 4)), (Fraction(1, 2), Fraction(1, 2)),
]


def _knots(onsets_pls: list[tuple[Fraction, int]]) -> list[EpisodeKnot]:
    """Knots at the given (onset, pitch level); the degree is the level's own, in an opening on 1."""
    return [EpisodeKnot(onset=o, degree=(pl % 7) + 1, pitch_level=pl) for o, pl in onsets_pls]


def _position(*, onset: int, knot_pl: int | None) -> GridPosition:
    return GridPosition(
        onset=Fraction(onset, 8), duration=Fraction(1, 8), beat_strength="weak",
        is_knot=knot_pl is not None, knot_pl=knot_pl, chord_tones=None,
    )


def _solo(
    *,
    grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    deaths: list[SolveDeath] | None = None,
    allowed: frozenset[int] | None = None,
    soft_last_window: int = 0,
    neighbour: ExistingVoiceGrid | None = None,
) -> SolverResult | None:
    return solve_episode_voice(
        rhythm_grid=grid, knots=knots, existing_voice=neighbour,
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, metre=_METRE, mode="major",
        config=a_solver_config(),
        comp_pl_low=-_BAND if allowed is not None else None,
        comp_pl_high=_BAND if allowed is not None else None,
        allowed_pls=allowed, soft_last_window=soft_last_window,
        soft_last_pull=1.0 if soft_last_window else 0.0, infeasible_out=deaths,
    )


# --- the mask: it reads the pinning, nothing else --------------------------------------------


def check_two_adjacent_hard_knots_on_one_level_are_pinned() -> None:
    grid = [_position(onset=0, knot_pl=0), _position(onset=1, knot_pl=7),
            _position(onset=2, knot_pl=7)]
    assert pinned_restrike_mask(grid=grid, soft_knots=frozenset()) == (False, False, True)


def check_equal_levels_either_side_of_a_free_position_are_not_pinned() -> None:
    grid = [_position(onset=0, knot_pl=7), _position(onset=1, knot_pl=None),
            _position(onset=2, knot_pl=7)]
    assert pinned_restrike_mask(grid=grid, soft_knots=frozenset()) == (False, False, False)


def check_adjacent_knots_on_different_levels_are_not_pinned() -> None:
    grid = [_position(onset=0, knot_pl=0), _position(onset=1, knot_pl=1)]
    assert pinned_restrike_mask(grid=grid, soft_knots=frozenset()) == (False, False)


def check_a_softened_knot_pins_nothing_on_either_side() -> None:
    grid = [_position(onset=0, knot_pl=7), _position(onset=1, knot_pl=7),
            _position(onset=2, knot_pl=7)]
    assert pinned_restrike_mask(grid=grid, soft_knots=frozenset({1})) == (False, False, False)


def check_softening_a_position_that_is_not_a_knot_is_refused() -> None:
    grid = [_position(onset=0, knot_pl=0), _position(onset=1, knot_pl=None)]
    with pytest.raises(AssertionError, match="must each name a knot"):
        pinned_restrike_mask(grid=grid, soft_knots=frozenset({1}))


def check_the_softened_knots_are_exactly_the_anchored_ones() -> None:
    assert softened_knots(anchors=[None, 3, None, -1]) == frozenset({1, 3})


# --- HOLD: a re-strike the skeleton pins solves, on the pin ----------------------------------


def check_a_solo_line_whose_skeleton_pins_a_restrike_solves_on_the_pin() -> None:
    """pl 0, an octave leap onto pl 7, pl 7 again -- all knots. This returned None on `repeat`."""
    knots = _knots([(Fraction(0), 0), (Fraction(1, 4), 7), (Fraction(1, 2), 7)])
    result = _solo(grid=_QUARTERS, knots=knots)
    assert result is not None
    assert result.pitch_levels == (0, 7, 7), result


def check_three_pinned_equal_knots_and_a_rising_successor_solve() -> None:
    """The seed-1018 shape: pl 2 three times, then pl 4. With the repeat exemption alone the third
    knot dies on the R015 step-down (its predecessors repeated); the pin exempts that too, and the
    rise after the third, which is not a step down either."""
    grid = [(Fraction(i, 8), Fraction(1, 8)) for i in range(4)]
    knots = _knots([(Fraction(0), 2), (Fraction(1, 8), 2), (Fraction(1, 4), 2), (Fraction(3, 8), 4)])
    result = _solo(grid=grid, knots=knots)
    assert result is not None
    assert result.pitch_levels == (2, 2, 2, 4), result


def check_a_pair_leader_whose_skeleton_pins_a_restrike_solves_on_the_pin() -> None:
    """The joint solve's leader pinned on pl 2 twice against a follower stepping down. This returned
    None on `leader_repeat`."""
    leader = PairVoiceInput(
        rhythm_grid=_QUARTERS,
        knots=_knots([(Fraction(0), 0), (Fraction(1, 4), 2), (Fraction(1, 2), 2)]),
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, is_above=True, base_pos=5 * 7,
    )
    follower = PairVoiceInput(
        rhythm_grid=[(Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1, 2))],
        knots=_knots([(Fraction(0), 0), (Fraction(1, 2), -1)]),
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, is_above=False, base_pos=4 * 7,
    )
    pair = solve_episode_pair(
        leader=leader, follower=follower, metre=_METRE, mode="major", config=a_solver_config(),
    )
    assert pair is not None
    assert (pair[0].pitch_levels, pair[1].pitch_levels) == ((0, 2, 2), (0, -1)), pair


# --- MUST-REJECT: every other repeat keeps both vetoes ---------------------------------------


def check_a_restrike_reached_through_a_free_position_is_still_vetoed() -> None:
    """The same pl 7 twice, but the first is a FREE position the bound leaves only pl 7: nothing is
    pinned, the repeat is the solver's own, and it still empties the column on `repeat`."""
    deaths: list[SolveDeath] = []
    knots = _knots([(Fraction(0), 0), (Fraction(1, 2), 7)])
    assert _solo(grid=_QUARTERS, knots=knots, deaths=deaths, allowed=frozenset({7})) is None
    assert [d.vetoes for d in deaths] == [(("repeat", 1),)], deaths


def check_a_restrike_onto_a_softened_last_knot_is_still_vetoed() -> None:
    """pl 7 twice on knots, but the last is SOFT (a one-step window): it is not pinned, so the
    re-strike stays forbidden and the line yields the step to pl 6."""
    knots = _knots([(Fraction(0), 0), (Fraction(1, 4), 7), (Fraction(1, 2), 7)])
    result = _solo(grid=_QUARTERS, knots=knots, soft_last_window=1)
    assert result is not None
    assert result.pitch_levels == (0, 7, 6), result


def check_a_pair_leader_restrike_reached_through_a_free_position_is_still_vetoed() -> None:
    deaths: list[SolveDeath] = []
    leader = PairVoiceInput(
        rhythm_grid=_QUARTERS, knots=_knots([(Fraction(0), 0), (Fraction(1, 2), 2)]),
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, is_above=True, base_pos=5 * 7,
        comp_pl_low=-_BAND, comp_pl_high=_BAND, allowed_pls=frozenset({2}),
    )
    follower = PairVoiceInput(
        rhythm_grid=[(Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1, 2))],
        knots=_knots([(Fraction(0), 0), (Fraction(1, 2), -1)]),
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, is_above=False, base_pos=4 * 7,
    )
    assert solve_episode_pair(
        leader=leader, follower=follower, metre=_METRE, mode="major", config=a_solver_config(),
        infeasible_out=deaths,
    ) is None
    assert [d.vetoes for d in deaths] == [(("leader_repeat", 1),)], deaths


def _licensed_suspension(*, resolution_pl: int, deaths: list[SolveDeath]) -> SolverResult | None:
    """pl 1 prepared on a free weak position and re-struck on the strong beat 3 against a held pl 0
    below -- a second, so the repeat is LICENSED as a suspension (past the zone onset), not pinned
    (both positions are free, the bound leaving only pl 1) -- then a knot on *resolution_pl*."""
    grid = [(Fraction(i, 4), Fraction(1, 4)) for i in range(4)]
    below = ExistingVoiceGrid(
        degrees=(1, 1, 1, 1), pitch_levels=(0, 0, 0, 0), opening_degree=1, is_above=False,
    )
    return _solo(
        grid=grid, knots=_knots([(Fraction(0), 0), (Fraction(3, 4), resolution_pl)]),
        deaths=deaths, allowed=frozenset({1}), neighbour=below,
    )


def check_a_licensed_suspension_still_resolves_down_by_step() -> None:
    """Resolving to pl 0 (a step down) solves; the same suspension moving UP to pl 3 is vetoed by the
    R015 step-down -- the pin exemption did not reach an unpinned repeat."""
    assert _licensed_suspension(resolution_pl=0, deaths=[]) is not None
    deaths: list[SolveDeath] = []
    assert _licensed_suspension(resolution_pl=3, deaths=deaths) is None
    assert [d.vetoes for d in deaths] == [(("suspension_resolution", 1),)], deaths
