"""The FIGURE PLAN draw: the right hand's role, rhythm and restatement shift for every bar of a piece
(scarlatti_genre.md S2.7, S4 G3).

Every probability is the measured table's (`planner.figure_plan_load`), none authored. Bar by bar, on one seeded
stream (A005):

1. the ROLE: a bar RESTATES the bar before at the measured rate given whether the bar before itself restated (the
   chain: restatements come in short runs); a bar that does not restate STATES the head when its figure, measured,
   recurs from earlier in the piece, else it is FREE. The first bar states.
2. the CELL: a restated bar repeats the bar before's rhythm (that is what restating it means); any other keeps the bar
   before's rhythm at the measured rate, else draws a cell weighted by its measured count.
3. the SHIFT of a restated bar, weighted by the measured shifts (diatonic steps).
4. the LEFT HAND's cell, on its own stream (so the right hand's plan is the same with or without it): the bar
   before's rhythm kept at the measured rate, else a cell weighted by its measured count.

The cells drawn are the measured ones whose every value is at least the engine's shortest sounding value
(`PIECE_VERTICAL_MIN_DURATION`, a 16th): the 32nds of this corpus are written-out ornaments, which the engine does not
render as such. Pure: a function of the table, the bar count and the seed.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

from common.constants_piece import PIECE_VERTICAL_MIN_DURATION
from common.domain_figure_plan import FIGURE_FREE, FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from planner.figure_plan_load import MetreFigures, load_figure_plan
from planner.grip_plan import draw_grip_plan
from planner.grip_plan_load import load_grip_plan
from planner.grip_plan_lower_load import load_lower_texture

# The plan's own seeded streams (A005), clear of every other axis read against one seed (constants_form's note):
# the right hand's, and the left hand's.
_SALT: int = 911
_LOWER_SALT: int = 919


def _weighted(*, rng: random.Random, items: list, weights: list[int]):
    return rng.choices(items, weights=weights, k=1)[0]


def _role(*, rng: random.Random, table: MetreFigures, before: str | None) -> str:
    """One bar's role given the role before it (None: the piece's first bar, which states)."""
    if before is None:
        return FIGURE_STATE
    chain = table.after_restated if before == FIGURE_RESTATE else table.after_other
    if rng.random() < chain.p:
        return FIGURE_RESTATE
    return FIGURE_STATE if rng.random() < table.recur.p else FIGURE_FREE


def _sounding(*, cells: tuple[tuple[tuple[Fraction, ...], int], ...], hand: str,
              ) -> tuple[list[tuple[Fraction, ...]], list[int]]:
    """The measured cells whose every value the engine sounds (a 16th or longer), and their counts."""
    usable: list[tuple[tuple[Fraction, ...], int]] = [(c, n) for c, n in cells if min(c) >= PIECE_VERTICAL_MIN_DURATION]
    assert usable, (
        f"no measured {hand} cell has every value at or above {PIECE_VERTICAL_MIN_DURATION}; the metre's table "
        f"cannot give the {hand} a rhythm -- re-mine or compose in another metre")
    return [c for c, _ in usable], [n for _, n in usable]


def _lower_part(*, table: MetreFigures, total_bars: int, seed: int) -> tuple[tuple[Fraction, ...], ...]:
    """The left hand's cell per bar, on its own stream (module docstring, 4)."""
    items, weights = _sounding(cells=table.lower_cells, hand="left hand")
    rng: random.Random = random.Random(seed + _LOWER_SALT)
    out: list[tuple[Fraction, ...]] = []
    for i in range(total_bars):
        kept: bool = bool(i) and rng.random() < table.lower_kept.p
        out.append(out[-1] if kept else _weighted(rng=rng, items=items, weights=weights))
    return tuple(out)


def draw_figure_plan(*, table: MetreFigures, total_bars: int, seed: int) -> FigurePlan:
    """The plan for a piece of *total_bars* bars (module docstring)."""
    assert total_bars >= 1, f"a figure plan needs at least one bar, got {total_bars}"
    cell_items, cell_weights = _sounding(cells=table.cells, hand="right hand")
    shift_items: list[int] = sorted(table.shifts)
    shift_weights: list[int] = [table.shifts[s] for s in shift_items]
    rng: random.Random = random.Random(seed + _SALT)
    roles: list[str] = []
    cells: list[tuple[Fraction, ...]] = []
    shifts: list[int] = []
    for i in range(total_bars):
        role: str = _role(rng=rng, table=table, before=roles[-1] if roles else None)
        shift: int = 0
        if role == FIGURE_RESTATE:
            cell: tuple[Fraction, ...] = cells[-1]
            shift = _weighted(rng=rng, items=shift_items, weights=shift_weights)
        elif i and rng.random() < table.rhythm_kept.p:
            cell = cells[-1]
        else:
            cell = _weighted(rng=rng, items=cell_items, weights=cell_weights)
        roles.append(role)
        cells.append(cell)
        shifts.append(shift)
    return FigurePlan(roles=tuple(roles), cells=tuple(cells), shifts=tuple(shifts),
                      lower_cells=_lower_part(table=table, total_bars=total_bars, seed=seed))


def figure_plan_for_piece(*, slice_name: str, metre: tuple[int, int], total_bars: int, seed: int,
                          grip_bars: frozenset[int] = frozenset(), phrases: tuple[tuple[int, int], ...] = (),
                          textures: dict | None = None) -> FigurePlan:
    """Load the slice's table for *metre* and draw the piece's plan; with *grip_bars* (the 0-based body bars of a
    gripping surface, `planner.grip_plan.grip_body_bars`) also its GRIP plan, on its own streams (G3d), so the figure
    plan is the same with or without it. Empty *grip_bars* draws no grip plan. *phrases* and *textures* (the phrase
    plan's, P3) draw the grips by phrase (`planner.grip_plan` step 8)."""
    # 6/4 and 6/8 share the compound-duple accent pattern, at different written note values.
    source_metre = (6, 8) if metre == (6, 4) else metre
    scale = Fraction(source_metre[1], metre[1])
    plan: FigurePlan = draw_figure_plan(table=load_figure_plan(slice_name=slice_name, metre=source_metre),
                                        total_bars=total_bars, seed=seed)
    if grip_bars:
        table = load_grip_plan(slice_name=slice_name, metre=source_metre)
        grip = draw_grip_plan(table=table, texture=load_lower_texture(slice_name=slice_name, metre=source_metre),
                              plan=plan, bars=grip_bars, seed=seed, phrases=phrases, textures=textures)
        plan = replace(plan, grips=grip)
    if scale != 1:
        grips = (replace(plan.grips, grid=plan.grips.grid * scale, shortest=plan.grips.shortest * scale)
                 if plan.grips is not None else None)
        plan = replace(plan, grips=grips, cells=tuple(tuple(d * scale for d in cell) for cell in plan.cells),
                       lower_cells=tuple(tuple(d * scale for d in cell) for cell in plan.lower_cells))
    return plan
