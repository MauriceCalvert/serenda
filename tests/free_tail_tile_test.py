"""Tests for the directed free tail's grid (episode.render_grids_tile._tiled_tail_grid).

The tail is a PATH: it departs an opening and arrives at a target, so its grid must carry a
departure and an arrival. One position is not a path, and the solver refuses it outright
(`solver_path.solve_episode_voice` asserts >= 2 positions and >= 2 knots) -- so a window shorter
than one tile used to LOSE THE SEED rather than render a shorter tail (#0502).

The rule these pin: the window is whatever the episode has left, its LENGTH is not the tiler's
business, and a window too short for two tiles diminishes the pattern -- halving it, keeping its
proportions -- until it holds two.
"""
from __future__ import annotations

from fractions import Fraction

from episode.render_grids_tile import _tiled_tail_grid
from episode.rhythm_transform_types import TransformSpec

_WHOLE: Fraction = Fraction(1)


def _transform() -> TransformSpec:
    """The `original` transform: durations pass through unchanged, so the tiled pattern IS the
    base durations and these fixtures exercise the TILER, not the transform vocabulary."""
    return TransformSpec(
        name="original", type="original", subdivisions=(1,), subdivision_pattern="equal",
        min_input_duration=Fraction(1, 64), weight=1.0, scope="any")


def _grid(*, base: tuple[Fraction, ...], window: Fraction):
    return _tiled_tail_grid(
        base_durations=base, transform=_transform(),
        tail_onset=Fraction(0), episode_end=window)


def check_a_long_window_tiles_the_pattern_unchanged() -> None:
    """CONTROL: a window several tiles wide repeats the pattern and is untouched by the
    diminution rule -- every existing tail keeps the rhythm it had."""
    grid = _grid(base=(Fraction(1, 4),), window=_WHOLE)
    assert [d for _o, d in grid.positions] == [Fraction(1, 4)] * 4


def check_the_last_tile_is_shortened_to_land_on_the_end() -> None:
    """CONTROL: the tail fills its window exactly, leaving no hole for the next stamp."""
    grid = _grid(base=(Fraction(3, 8),), window=_WHOLE)
    assert sum(d for _o, d in grid.positions) == _WHOLE
    assert grid.positions[-1][1] == Fraction(1, 4)


def check_a_window_shorter_than_one_tile_still_makes_a_path() -> None:
    """THE defect (#0502). A window of 1/4 against a 1/2 tile used to yield ONE truncated
    position, which the solver refuses -- so the seed was lost, not rendered shorter."""
    grid = _grid(base=(Fraction(1, 2),), window=Fraction(1, 4))
    assert len(grid.positions) >= 2
    assert sum(d for _o, d in grid.positions) == Fraction(1, 4)


def check_a_window_exactly_one_tile_wide_still_makes_a_path() -> None:
    """The boundary: a window equal to the tile fits once, which is still not a path."""
    grid = _grid(base=(Fraction(1, 2),), window=Fraction(1, 2))
    assert len(grid.positions) >= 2
    assert sum(d for _o, d in grid.positions) == Fraction(1, 2)


def check_diminution_keeps_the_patterns_proportions() -> None:
    """The pattern is HALVED, not flattened: a long-short tile stays long-short, so the tail
    keeps its rhythmic identity at any window size."""
    grid = _grid(base=(Fraction(1, 2), Fraction(1, 4)), window=Fraction(3, 8))
    durs = [d for _o, d in grid.positions]
    assert durs[0] == 2 * durs[1], durs
    assert sum(durs) == Fraction(3, 8)


def check_a_very_short_window_still_makes_a_path() -> None:
    """N-general down to a sliver: the rule is stated once and holds for any window, so no
    caller ever has to reason about how many bars are left."""
    grid = _grid(base=(_WHOLE,), window=Fraction(1, 32))
    assert len(grid.positions) >= 2
    assert sum(d for _o, d in grid.positions) == Fraction(1, 32)


def check_every_position_lies_inside_the_window() -> None:
    """The R016 contract the caller relies on: nothing the tiler emits starts at or past the
    episode end, at any window size."""
    for window in (Fraction(1, 8), Fraction(1, 3), Fraction(7, 16), _WHOLE, Fraction(5, 2)):
        grid = _grid(base=(Fraction(1, 2), Fraction(1, 4)), window=window)
        assert all(0 <= o < window for o, _d in grid.positions), (window, grid.positions)
        assert all(o + d <= window for o, d in grid.positions), (window, grid.positions)
        assert sum(d for _o, d in grid.positions) == window, window
