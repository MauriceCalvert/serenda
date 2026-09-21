# Degree convention: 1-based. Duration convention: whole-note units.
"""A repetition's FOLLOWER fills the span the repetition advances over (#0439 class 1).

The operator heard "a stuttered rest" inside an episode. Measured over fourteen pieces, every
instance was a repetition that was both FRAGMENTED (it states n of the skeleton's notes) and
realised on the transform path: the repetition advances a whole statement whatever fragment it
states, the LEADER's grid is extended to the repetition's end unconditionally, and the follower's
was extended only when the repetition happened to close the episode. So an interior fragment left
the follower with no grid over the remainder and the texture collapsed to a solo -- up to half a
bar of silence.

These fixtures pin the three properties the repair rests on. Re-gate the extension on position
and the first fails; drop the truncation and the second fails; make the filling positions knots
(so the extension restates skeleton material instead of letting the solver thin) and the third
fails.
"""
from __future__ import annotations

from fractions import Fraction

from episode.render_grids import _follower_rep_grid
from episode.rhythm_transform import TransformSpec, TransformedGrid

_METRE: tuple[int, int] = (4, 4)


def _original() -> TransformSpec:
    """The identity transform: durations unchanged, every position a knot."""
    return TransformSpec(
        name="original", type="original", subdivisions=(), subdivision_pattern="equal",
        min_input_duration=Fraction(1, 16), weight=1.0, scope="any",
    )


def _grid_end(grid: TransformedGrid) -> Fraction:
    """Where the grid's last position ends."""
    onset, dur = grid.positions[-1]
    return onset + dur


def check_a_fragmented_follower_reaches_the_repetition_end() -> None:
    """A fragment a quarter long inside a repetition a whole note long must still be given a
    grid to the end of that repetition -- this is #0439's hole, and gating the extension on
    `is_last_rep` is what let it open at every interior repetition."""
    grid: TransformedGrid = _follower_rep_grid(
        base_durations=(Fraction(1, 8), Fraction(1, 8)), transform=_original(),
        rep_onset=Fraction(0), rep_end=Fraction(1), metre=_METRE,
    )
    assert _grid_end(grid) == Fraction(1), (
        f"the follower stops at {_grid_end(grid)} of a span ending at 1 -- "
        f"{Fraction(1) - _grid_end(grid)} of silence, #0439's hole"
    )


def check_an_overlong_follower_is_still_cut_at_the_repetition_end() -> None:
    """The extension must not cost the truncation: a lower line longer than the span still ends
    at it, or the repetition writes over its successor."""
    grid: TransformedGrid = _follower_rep_grid(
        base_durations=(Fraction(1, 2),) * 4, transform=_original(),
        rep_onset=Fraction(0), rep_end=Fraction(1), metre=_METRE,
    )
    assert _grid_end(grid) == Fraction(1), (
        f"the follower overruns its span, ending at {_grid_end(grid)} past 1"
    )


def check_the_filling_positions_are_free_not_knots() -> None:
    """The motor THINS, it does not HALT (operator ruling 2026-09-19) and it does not RESTATE:
    the fragment's own positions stay knots and every position added to reach the repetition's
    end is FREE, so the solver writes a line there against the leader rather than the skeleton
    being stamped a second time."""
    base: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 8))
    grid: TransformedGrid = _follower_rep_grid(
        base_durations=base, transform=_original(),
        rep_onset=Fraction(0), rep_end=Fraction(1), metre=_METRE,
    )
    assert len(grid.positions) > len(base), "nothing was added to reach the repetition's end"
    assert all(grid.knot_mask[:len(base)]), "the fragment's own positions must stay knots"
    assert not any(grid.knot_mask[len(base):]), (
        f"an added position is a knot: {grid.knot_mask} -- the extension would restate "
        f"skeleton material instead of letting the solver thin"
    )
