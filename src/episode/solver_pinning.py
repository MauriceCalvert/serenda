"""A re-strike the SKELETON ITSELF PINS: the one place the anti-stasis vetoes yield (#0377).

The episode skeleton is a literal excerpt of a certified subject. Where two ADJACENT knots pin
the same pitch level, the subject states a re-struck note. At a hard knot a voice's candidate
set is that single skeleton level, so every state arriving at the second knot already sounds it
and every transition into it is a re-strike: the anti-stasis veto (the solo line's HC1, the
pair solve's leader repeat) empties the column, and the repetition is refused (L030) for
stating its own subject. No rhythm transform rescues it below an eighth -- every diminish
carries `min_input_duration` 1/8 or 1/4, so it cannot put a free position between the knots.

So the vetoes yield to the pin, and ONLY to the pin. A pinned repeat is not stasis the solver
chose -- there was nothing else to choose -- and it is not a suspension the licence admitted,
so the R015 step-down that resolves a licensed repeat does not follow it either (a subject that
pins three equal notes would otherwise still refuse one column later). At a free position or a
SOFTENED knot (a window, a soft last knot) the voice has alternatives, a repeat is a choice, and
both vetoes keep their full force.

A hard-pinned re-strike empties its column unconditionally, so the exemption can only fire
inside a solve that returns None without it: no line that realises today changes.
"""
from __future__ import annotations

from episode.solver_types_data import GridPosition


def pinned_restrike_mask(
    *, grid: list[GridPosition], soft_knots: frozenset[int],
) -> tuple[bool, ...]:
    """Per grid index, True where this position AND the one before it are knots pinned HARD to
    the same pitch level -- a re-strike the skeleton states and the voice cannot avoid.

    *soft_knots* are the grid indices whose knot the caller SOFTENED (widened to a window): there
    the candidate set is not the skeleton singleton, the voice can move, and nothing is pinned.
    Each caller derives it from the expression that builds its own candidate lists, so the mask
    reads the pinning itself and cannot drift from it."""
    assert grid, "pinned_restrike_mask: an empty grid pins nothing -- the solve has no positions"
    assert all(0 <= i < len(grid) and grid[i].is_knot for i in soft_knots), (
        f"pinned_restrike_mask: softened indices {sorted(soft_knots)} must each name a knot of "
        f"this {len(grid)}-position grid -- only a knot has a skeleton pin to soften"
    )
    hard: list[bool] = [gp.is_knot and i not in soft_knots for i, gp in enumerate(grid)]
    return tuple(
        i > 0 and hard[i] and hard[i - 1] and grid[i].knot_pl == grid[i - 1].knot_pl
        for i in range(len(grid))
    )


def softened_knots(*, anchors: list[int | None]) -> frozenset[int]:
    """The grid indices a pair-solve voice's candidate builder softened. `_voice_legal` records a
    knot's skeleton level as its anchor exactly where it widened that knot to a window, and None
    at a hard knot or a free position -- so a non-None anchor IS a softened knot."""
    return frozenset(i for i, anchor in enumerate(anchors) if anchor is not None)
