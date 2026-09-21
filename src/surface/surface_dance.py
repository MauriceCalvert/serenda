"""Dance rhythm primitives for the surface algebra (surface_algebra.md S7.2 -- more sub-genres in minutes).

Each baroque dance whose identity is carried by its RHYTHM alone (Bob's audition programme) is a
per-bar cell schedule reusing the arioso melody/accompaniment/voicing verbatim -- only the rhythm
plane changes. A shared engine (`_dance_cells`) spins a dance's statement cell across the body and
settles the last bar on its cadence cell; the thin table entries (`bourree`/`gavotte`/`sarabande`)
name the dance. Cells are whole-note durations summing to the bar (asserted, so a mistyped cell or a
wrong metre fails loud). Deterministic (A005): the per-bar cell is a pure function of bar position.

Metre note: the pulsing-triad accompaniment strikes on the metre's STRONG beats. In 4/4 those are
beats 1 and 3 -- two strikes a bar (the bourree/gavotte "felt in two"); in 3/4 beats 1 and 3 of the
three-crotchet bar. The strike count follows from the declared metre, NO accompaniment change (the
same strangler-fig win the siciliano got at 6/8).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import AriosoPlan, FigurationSpec

from surface.surface_types import Rhythm, SurfaceFrame

_F = Fraction
# Per-dance (statement cell, cadence cell), whole-note durations summing to the bar.
_DANCE_STATEMENT: dict[str, tuple[Fraction, ...]] = {
    # Bourree (4/4, cut-time feel): crotchet + two quavers, twice -- brisk driving quavers felt in two.
    "bourree": (_F(1, 4), _F(1, 8), _F(1, 8), _F(1, 4), _F(1, 8), _F(1, 8)),
    # Gavotte (4/4): crotchet, crotchet, two-quaver, crotchet -- a square tread that trips at beat 3.
    "gavotte": (_F(1, 4), _F(1, 4), _F(1, 8), _F(1, 8), _F(1, 4)),
    # Sarabande (3/4): crotchet, DOTTED-crotchet on beat 2, quaver -- the agogic beat-2 lean, in the cell.
    "sarabande": (_F(1, 4), _F(3, 8), _F(1, 8)),
}
_DANCE_CADENCE: dict[str, tuple[Fraction, ...]] = {
    "bourree": (_F(1, 4), _F(1, 8), _F(1, 8), _F(1, 2)),     # the quavers, then a held minim -- a landing
    "gavotte": (_F(1, 4), _F(1, 4), _F(1, 2)),               # two crotchets settling onto a held minim
    "sarabande": (_F(1, 4), _F(1, 2)),                       # step, then hold beat 2 through 3 -- monumental
}


def _dance_cells(*, name: str, span: FigurationSpec, bl: Fraction) -> list[list[Fraction]]:
    """One duration cell per span bar: the dance's statement, the last bar its cadence. Each cell sums
    to the bar (asserted -- a wrong metre/bl or a mistyped cell fails loud, never a shifted grid)."""
    assert name in _DANCE_STATEMENT, (
        f"dance rhythm {name!r} is not a registered dance ({sorted(_DANCE_STATEMENT)}); add its "
        f"statement + cadence cells to surface_dance first"
    )
    out: list[list[Fraction]] = []
    for i in range(span.bars):
        cell = _DANCE_CADENCE[name] if i == span.bars - 1 else _DANCE_STATEMENT[name]
        assert sum(cell, Fraction(0)) == bl, (
            f"{name} cell {cell} sums to {sum(cell, Fraction(0))}, not one bar ({bl}); the dance's "
            f"metre and the cell must agree (bourree/gavotte 4/4, sarabande 3/4)"
        )
        out.append(list(cell))
    return out


# `plan` is on the Rhythm interface and no dance reads it -- a dance cell is a pure function of bar
# position, not of an arioso bar class. The `None` default is that statement (#0372: only the
# primitives that CONSUME the plan require one, and these do not).
def bourree(
    *, span: FigurationSpec, frame: SurfaceFrame, metre: tuple[int, int], bl: Fraction,
    plan: AriosoPlan | None = None,
) -> list[list[Fraction]]:
    return _dance_cells(name="bourree", span=span, bl=bl)


def gavotte(
    *, span: FigurationSpec, frame: SurfaceFrame, metre: tuple[int, int], bl: Fraction,
    plan: AriosoPlan | None = None,
) -> list[list[Fraction]]:
    return _dance_cells(name="gavotte", span=span, bl=bl)


def sarabande(
    *, span: FigurationSpec, frame: SurfaceFrame, metre: tuple[int, int], bl: Fraction,
    plan: AriosoPlan | None = None,
) -> list[list[Fraction]]:
    return _dance_cells(name="sarabande", span=span, bl=bl)


DANCE_RHYTHMS: dict[str, Rhythm] = {"bourree": bourree, "gavotte": gavotte, "sarabande": sarabande}
