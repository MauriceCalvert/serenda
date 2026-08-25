"""Resolve mined distributions to concrete values by position (recipe_driven_realizer.md S6.3-6.4).

Each resolver reads a mined `Dist` and the `Locus` selector to produce ONE deterministic value for
a run. `condition_currency` is the one named subdivision transform (S6.4): it re-centres the mined
currency onto the genre grain and clamps every note-value to a VALID one (the engine's 1/16 floor
-- a mined 1/32 has no engraveable duration, so its weight merges into 1/16). Merging preserves the
weight sum, so the result is a valid sum-100 `Dist`. No RNG (A005).
"""
from __future__ import annotations

# sg_constants.VALID_DURATIONS is the GENERATOR vocabulary (== GENERATOR_DURATIONS, 1/16 floor) --
# what the realizer may CONSTRUCT, deliberately NOT constants_duration's carry vocabulary whose
# LEGAL_GRID reaches 1/32 for stamped gestures. The realizer never constructs a demisemiquaver.
from theory.sg_constants import VALID_DURATIONS

from realizer.realize_context import (
    KIND_AXIS, KIND_CONTOUR, KIND_CURRENCY, KIND_DIRECTION, KIND_RUNLEN, RealizeCtx,
)
from realizer.realize_dist import Dist, make_dist

MINE_BASE_SUBDIVISION: int = 16     # the corpus dominant subdivision the mine is relative to (S6.4)

# The CONSTRUCTED note-value denominators = the 1/denom members of the generator vocabulary
# ({2,4,8,16}; the 1/16 floor). Derived from the single source of truth (L002/L017), never
# re-listed. NOT the engraveable/legal set -- a Note may CARRY a 1/32 (LEGAL_GRID), but the
# realizer never CONSTRUCTS one, so 32 is absent here by construction of the generator vocabulary.
_VALID_DENOMS: frozenset[int] = frozenset(
    d.denominator for d in VALID_DURATIONS if d.numerator == 1
)
FINEST_DENOM: int = max(_VALID_DENOMS)      # the finest CONSTRUCTED grain (1/16) -- the cadence drive


def _clamp_denom(denom: int) -> int:
    """The nearest engraveable denominator to *denom* (a mined 1/32 -> 1/16; a whole-note -> 1/2)."""
    return min(_VALID_DENOMS, key=lambda v: (abs(v - denom), v))


def condition_currency(*, currency: Dist, base_subdivision: int) -> Dist:
    """Re-centre the mined currency onto *base_subdivision* and clamp each note-value to an
    engraveable denominator, merging collisions (S6.4). Throws on an infeasible grain (L021)."""
    assert base_subdivision >= 1, (
        f"base_subdivision must be a positive int (the genre grain, e.g. 16); got {base_subdivision!r}"
    )
    merged: dict[int, int] = {}
    for denom, weight in currency.pairs:
        conditioned = _clamp_denom(int(denom) * base_subdivision // MINE_BASE_SUBDIVISION)
        merged[conditioned] = merged.get(conditioned, 0) + weight
    return make_dist(weights=merged)   # make_dist -> Dist asserts the sum is still exactly 100


def resolve_currency(*, ctx: RealizeCtx) -> int:
    """The BAR's note-value denominator (conditioned currency). Resolved on the BAR-STABLE ordinal
    so every run in a bar shares ONE grain -- a per-run pick blocks a coarse run mid-bar and lurches
    the pulse (a rhythm hiccup, operator ear 2026-07-16); a bar-uniform grain reads as a deliberate
    breath, with cross-bar variety intact."""
    conditioned = condition_currency(
        currency=ctx.recipe.note_denoms(), base_subdivision=ctx.locus.base_subdivision,
    )
    return int(conditioned.pick(
        index=ctx.locus.stream_index(kind=KIND_CURRENCY, ordinal=ctx.bar_ordinal0)))


def resolve_run_len(*, ctx: RealizeCtx) -> int:
    """The run's note count -- a deterministic sweep across the inclusive [lo, hi] band (S6.3)."""
    lo, hi = ctx.recipe.notes_per_run
    assert (lo, hi) != (0, 0), (
        f"figure {ctx.recipe.name!r} ({ctx.recipe.realize}) reached a note-maker with no authored "
        f"run length: notes_per_run is (0, 0). Shape is authored in base_recipes.yaml (#0293) -- add "
        f"a notes_per_run to figure {ctx.recipe.name!r} there (state_subject/suspend delegate and "
        f"never reach here, so a (0, 0) here is a missing authored band, not a legal empty run)."
    )
    span = hi - lo + 1
    return lo + ctx.locus.stream_index(kind=KIND_RUNLEN, ordinal=ctx.run_ordinal0) % span


def resolve_contour(*, ctx: RealizeCtx) -> str:
    """The BAR's contour token ('arch'/'up'/'down'); 'up' when the figure mines no contour. Resolved
    on the BAR-STABLE ordinal so every run in a bar sweeps ONE direction -- a per-run flip would
    repeat a pitch two positions apart across the boundary (osc_mask hot). The arch turn-around is a
    phrase-level register envelope (per-bar), not a within-run reversal (S2.3/S5.1)."""
    if ctx.recipe.contour is None:
        return "up"
    return str(ctx.recipe.contour.pick(
        index=ctx.locus.stream_index(kind=KIND_CONTOUR, ordinal=ctx.bar_ordinal0)))


def resolve_direction(*, ctx: RealizeCtx) -> str:
    """The BAR's step direction ('up'/'down'); 'down' when the figure mines no direction (scale bias).
    Bar-stable (see resolve_contour) so a scale bar does not reverse mid-bar."""
    if ctx.recipe.direction is None:
        return "down"
    return str(ctx.recipe.direction.pick(
        index=ctx.locus.stream_index(kind=KIND_DIRECTION, ordinal=ctx.bar_ordinal0)))


def resolve_axis(*, ctx: RealizeCtx) -> int:
    """The oscillate BAR's off-axis reach in SEMITONES (never conflated with diatonic steps)."""
    assert ctx.recipe.axis_interval is not None, (
        f"figure {ctx.recipe.name!r} has no mined axis_interval -- the oscillate realizer needs one"
    )
    return int(ctx.recipe.axis_interval.pick(
        index=ctx.locus.stream_index(kind=KIND_AXIS, ordinal=ctx.bar_ordinal0)))
