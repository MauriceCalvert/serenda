"""The rhythm family -- a bar's duration cells (surface_algebra.md S4.2).

`RHYTHM` is the (2) family: a table from a rhythm name to a per-bar list of duration cells. `cantabile`
wraps the arioso's `arioso_rhythm` verbatim (the seed, S7.1). `dotted_compound` was the ONE new
primitive that made the siciliano a minutes-long declaration (S7.2): the long-short-long 6/8 lilt Bob
specified -- dotted-eighth, sixteenth, eighth per dotted beat, two beats a bar -- varied lightly around
the constant gait (a RUN opens one beat to even quavers, a REPOSE holds a phrase-end, a CADENTIAL
lands) but never abandoning the lilt. Deterministic (A005): the per-bar class is a pure function of
bar position, no RNG; the executor draws nothing. The arioso and siciliano genres these served are
gone and no live genre declares a `surface:` block, so the table is DORMANT (surface_algebra.md).
`cantabile` is the ONE rhythm that reads the AriosoPlan, and it asserts that for itself (#0372); the
other four read no plan at all, and their `plan=None` default is where they say so.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import AriosoPlan, FigurationSpec

from surface.surface_dance import DANCE_RHYTHMS
from surface.surface_figure import figure_cells
from surface.surface_types import Rhythm, SurfaceFrame
from surface.arioso_rhythm import arioso_rhythm

_DOTTED_BEATS: int = 2                                   # a 6/8 siciliano bar = two dotted-crotchet beats
# Per-beat proportions of ONE dotted beat (they sum to 1; scaled by the beat length):
_LILT_BEAT: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1, 6), Fraction(1, 3))   # dotted-8th,16th,8th
_RUN_BEAT: tuple[Fraction, ...] = (Fraction(1, 3), Fraction(1, 3), Fraction(1, 3))     # even quavers
_HELD_BEAT: tuple[Fraction, ...] = (Fraction(1, 1),)                                   # a held dotted beat


def cantabile(
    *, span: FigurationSpec, frame: SurfaceFrame, metre: tuple[int, int], bl: Fraction,
    plan: AriosoPlan | None,
) -> list[list[Fraction]]:
    """The arioso's cantabile rhythm (sustain/melisma/sigh), reused verbatim (S7.1)."""
    assert plan is not None, (
        "cantabile rhythm needs an AriosoPlan on the span (spec.arioso_plan) and none was drawn. It is "
        "the only rhythm that reads one, so the dispatch no longer demands it for the whole table "
        "(#0372) -- fix the planner, or declare a rhythm that needs no plan"
    )
    return arioso_rhythm(plan=plan, span=span, bl=bl)


def _bar_class(*, i: int, span_bars: int, abs_bar: int) -> str:
    """The siciliano's per-bar class (Bob): the span's last bar LANDS (cadential), the penultimate
    REPOSES to prepare it, every fourth absolute bar reposes at a phrase-end, one bar in four RUNs, the
    rest LILT. `i` is the 0-based bar within the span; `abs_bar` the 0-based bar in the piece."""
    if i == span_bars - 1:
        return "cadential"
    if i == span_bars - 2 or (abs_bar + 1) % 4 == 0:
        return "repose"
    if abs_bar % 4 == 2:
        return "run"
    return "lilt"


def _cell(*, cls: str, beat: Fraction) -> list[Fraction]:
    """One bar's durations for a siciliano class (two dotted beats). The lilt never fully drops: a run
    opens ONLY the first beat, a repose holds ONLY the first beat, a cadential holds both."""
    beats: dict[str, tuple[tuple[Fraction, ...], tuple[Fraction, ...]]] = {
        "lilt":      (_LILT_BEAT, _LILT_BEAT),
        "run":       (_RUN_BEAT, _LILT_BEAT),
        "repose":    (_HELD_BEAT, _LILT_BEAT),
        "cadential": (_HELD_BEAT, _HELD_BEAT),
    }
    first, second = beats[cls]
    return [beat * f for f in first] + [beat * f for f in second]


def dotted_compound(
    *, span: FigurationSpec, frame: SurfaceFrame, metre: tuple[int, int], bl: Fraction,
    plan: AriosoPlan | None = None,
) -> list[list[Fraction]]:
    """The siciliano lilt: per span bar, the dotted-beat cell for its class, each cell summing to a bar
    (asserted, so a mistyped proportion fails loud). Compound-duple only (a 6/8 siciliano gait)."""
    assert metre[0] % 3 == 0 and metre[0] // 3 == _DOTTED_BEATS, (
        f"dotted_compound is the 6/8 siciliano gait ({_DOTTED_BEATS} dotted beats); metre {metre} does "
        f"not group into {_DOTTED_BEATS} dotted beats -- use a compound-duple metre (6/8, 6/16)"
    )
    beat: Fraction = bl / _DOTTED_BEATS
    out: list[list[Fraction]] = []
    for i in range(span.bars):
        cls: str = _bar_class(i=i, span_bars=span.bars, abs_bar=span.start_bar - 1 + i)
        cell: list[Fraction] = _cell(cls=cls, beat=beat)
        assert sum(cell, Fraction(0)) == bl, (
            f"siciliano bar {span.start_bar + i} cell {cell} sums to {sum(cell, Fraction(0))}, not one "
            f"bar ({bl}); fix the per-beat proportions"
        )
        out.append(cell)
    return out


RHYTHM: dict[str, Rhythm] = {
    "cantabile": cantabile,
    "dotted_compound": dotted_compound,
    **DANCE_RHYTHMS,      # bourree / gavotte / sarabande -- more melody-led sub-genres, rhythm-only (S7.2)
    "figure_cells": figure_cells,   # the planned right-hand cells (surface_figure; scarlatti_genre.md S4 G3)
}
