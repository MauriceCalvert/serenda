"""The grip plan's draw and its fit to the figure plan (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S6.4,
`planner.grip_plan`, `common.domain_grip_plan`, `FigurePlan.grips`)."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain_figure_plan import FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from common.domain_grip_plan import GripHabit, GripPlan, GripStyle
from common.domain_surface import SurfaceRecipe
from common.grip_eligibility import eligible_indices
from planner.figure_plan import figure_plan_for_piece
from planner.figure_plan_load import Share
from planner.grip_plan import draw_grip_plan, grip_body_bars, trace_grip_plan
from planner.grip_plan_load import GripRow, load_grip_plan

_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_EIGHTHS: tuple[Fraction, ...] = (_E, _E, _E)
_RUN: tuple[Fraction, ...] = (_S,) * 6
_HABIT: GripHabit = GripHabit(stay=0.5, enter=0.5, rate=0.5, chain_bars=2, onsets=1, passages=1, redraws=0)
_STYLE: GripStyle = GripStyle(interval_by_role=(), shape_by_band=(), upper_kept=0.5, lower_kept=0.5)
_TABLE = load_grip_plan(slice_name="scarlatti_binary", metre=(3, 8))


def _grips(upper, lower, classes, lower_u=None) -> GripPlan:
    us = tuple(tuple(0.5 for _k in g) for g in lower) if lower_u is None else lower_u
    return GripPlan(upper=upper, lower=lower, upper_class=classes, lower_u=us, upper_habit=_HABIT,
                    lower_habit=_HABIT, grid=_E, shortest=_E, style=_STYLE)


def _plan(grips: GripPlan | None, cells=(_EIGHTHS, (_E, _S, _S, _E))) -> FigurePlan:
    return FigurePlan(roles=(FIGURE_STATE,) * len(cells), cells=cells, shifts=(0,) * len(cells),
                      lower_cells=(_EIGHTHS,) * len(cells), grips=grips)


def check_a_fitting_grip_plan_is_carried() -> None:
    plan = _plan(_grips(((0, 2), (0, 3)), ((1,), ()), ("third", "sixth")))
    assert plan.grips is not None


@pytest.mark.parametrize("upper,lower,classes,why", [
    (((), (1,)), ((), ()), ("", "third"), "eligible"),               # a 16th (bar 1 index 1 lasts a 16th)
    (((), (2,)), ((), ()), ("", "third"), "eligible"),               # off the 8th grid (offset 3/16)
    (((0,),), ((), ()), ("third", ""), "one entry per"),            # misaligned: one bar of RH grips for two bars
    (((), ()), ((0,), ()), ("third", ""), "class"),                  # a class on a bar without RH grips
    (((0,), ()), ((), ()), ("", ""), "class"),                       # RH grips without a class
])
def check_a_grip_plan_off_its_cells_is_refused(upper, lower, classes, why: str) -> None:
    """REJECT: FigurePlan refuses a grip it could never sound where Scarlatti's sit."""
    with pytest.raises(AssertionError, match=why):
        _plan(_grips(upper, lower, classes))


def _two_bar_plan(roles: tuple[str, str]) -> FigurePlan:
    return FigurePlan(roles=roles, cells=(_EIGHTHS, _EIGHTHS), shifts=(0, 0), lower_cells=(_EIGHTHS, _EIGHTHS))


def _forced(*, stay: Share, enter: Share, restate: Share):
    row: GripRow = GripRow(chain_bars=2, stay=stay, enter=enter, classes=(1, 0, 0))
    return replace(_TABLE, upper=replace(_TABLE.upper, rows=(row,)), lower=replace(_TABLE.lower, rows=(
        replace(row, classes=()),)), restate=restate)


@pytest.mark.parametrize("lower_u,why", [
    (((1.0,), ()), "target uniforms"),        # u at 1: outside [0, 1)
    (((-0.1,), ()), "target uniforms"),       # u below 0
    (((0.2, 0.7), ()), "target uniforms"),    # two uniforms for one left-hand grip onset
    (((), ()), "target uniforms"),            # none for it
    (((0.2,), (0.4,)), "target uniforms"),    # one on a bar with no left-hand grip
    (((0.2,),), "one entry per"),             # misaligned with the bars
])
def check_a_grip_plan_with_bad_target_uniforms_is_refused(lower_u, why: str) -> None:
    """REJECT (ruling D2): one u in [0, 1) per left-hand grip onset, aligned with `lower`; the twin with a fitting u
    is carried."""
    assert _plan(_grips(((), ()), ((1,), ()), ("", ""), lower_u=((0.2,), ()))).grips is not None
    with pytest.raises(AssertionError, match=why):
        _plan(_grips(((), ()), ((1,), ()), ("", ""), lower_u=lower_u))


def check_a_row_that_never_enters_hits_the_redraw_bound() -> None:
    """REJECT (ruling D1): a row with no entry can never grip; its walk is redrawn up to the bound, then refused by the
    assert -- never forced, never a fallback."""
    table = _forced(stay=Share(n=1, hits=0), enter=Share(n=1, hits=0), restate=Share(n=1, hits=0))
    with pytest.raises(AssertionError, match="gripped nowhere"):
        draw_grip_plan(table=table, plan=_two_bar_plan((FIGURE_STATE, FIGURE_STATE)), bars=frozenset({0, 1}), seed=3)


_SPARSE_SEED: int = 1   # a seed whose FIRST walk enters nowhere in either hand (asserted below)


def check_a_sparse_row_on_a_short_chain_is_redrawn_until_it_grips() -> None:
    """Ruling D1: enter 0.2 over a two-bar chain misses entirely on its first walk (redraws >= 1 proves it) and is
    redrawn, the row kept, until each hand grips; the same seed gives the same plan, redraws included."""
    table = _forced(stay=Share(n=10, hits=5), enter=Share(n=10, hits=2), restate=Share(n=1, hits=0))
    plan = _two_bar_plan((FIGURE_STATE, FIGURE_STATE))
    g = draw_grip_plan(table=table, plan=plan, bars=frozenset({0, 1}), seed=_SPARSE_SEED)
    assert g.upper_habit.redraws >= 1 and g.lower_habit.redraws >= 1
    assert g.upper_habit.onsets >= 1 and g.lower_habit.onsets >= 1
    assert (g.upper_habit.stay, g.upper_habit.enter) == (0.5, 0.2)          # the row drawn stays the same
    assert g == draw_grip_plan(table=table, plan=plan, bars=frozenset({0, 1}), seed=_SPARSE_SEED)
    assert len(g.lower_u[0]) == len(g.lower[0]) and len(g.lower_u[1]) == len(g.lower[1])


def check_a_restated_bar_copies_the_bar_before_s_grips() -> None:
    """Enter always, stay never: the second bar grips only by restatement, copying the first bar's indices."""
    table = _forced(stay=Share(n=1, hits=0), enter=Share(n=1, hits=1), restate=Share(n=1, hits=1))
    g = draw_grip_plan(table=table, plan=_two_bar_plan((FIGURE_STATE, FIGURE_RESTATE)), bars=frozenset({0, 1}),
                       seed=5)
    assert g.upper[0] and g.upper[1] == g.upper[0] and g.upper_class[1] == g.upper_class[0] == "third"
    assert g.lower[1] == ()                                             # the left hand restates nothing
    plain = draw_grip_plan(table=table, plan=_two_bar_plan((FIGURE_STATE, FIGURE_STATE)), bars=frozenset({0, 1}),
                           seed=5)
    assert plain.upper[1] == ()                                         # the twin: no restatement, no stay


@pytest.mark.parametrize("seed", [1, 2, 4, 7, 11])
def check_the_draw_is_eligible_seeded_and_leaves_the_figure_plan_alone(seed: int) -> None:
    bars = frozenset(range(2, 40))
    plain = figure_plan_for_piece(slice_name="scarlatti_binary", metre=(3, 8), total_bars=44, seed=seed)
    gripped = figure_plan_for_piece(slice_name="scarlatti_binary", metre=(3, 8), total_bars=44, seed=seed,
                                    grip_bars=bars)
    assert gripped.grips == figure_plan_for_piece(slice_name="scarlatti_binary", metre=(3, 8), total_bars=44,
                                                  seed=seed, grip_bars=bars).grips
    assert (plain.roles, plain.cells, plain.shifts, plain.lower_cells) == (
        gripped.roles, gripped.cells, gripped.shifts, gripped.lower_cells)
    g = gripped.grips
    for b, cell in enumerate(gripped.cells):
        assert set(g.upper[b]) <= set(eligible_indices(cell, grid=_E, shortest=_E))
        assert b in bars or not (g.upper[b] or g.lower[b])                # only body bars
    assert g.upper_habit.onsets == sum(len(x) for x in g.upper) >= 1 and g.lower_habit.onsets >= 1     # ruling D1
    assert all(len(u) == len(x) and all(0.0 <= v < 1.0 for v in u) for u, x in zip(g.lower_u, g.lower))  # ruling D2


def check_grip_body_bars_follow_the_recipe() -> None:
    class Span:
        start_bar, bars = 3, 2
    recipe = SurfaceRecipe(register="r", rhythm="r", deployment="d", accompaniment="a", voicing="v", grip="none")
    assert grip_body_bars(recipe=recipe, figurations=[Span()]) == frozenset()
    assert grip_body_bars(recipe=None, figurations=[Span()]) == frozenset()
    assert grip_body_bars(recipe=replace(recipe, grip="lockstep"), figurations=[Span()]) == frozenset({2, 3})


def check_the_trace_is_silent_without_grips() -> None:
    lines: list[str] = []

    class Tracer:
        def trace_decision(self, line: str) -> None:
            lines.append(line)
    trace_grip_plan(tracer=Tracer(), plan=None)
    trace_grip_plan(tracer=Tracer(), plan=_two_bar_plan((FIGURE_STATE, FIGURE_STATE)))
    assert not lines
    trace_grip_plan(tracer=Tracer(), plan=_plan(_grips(((0,), ()), ((), ()), ("third", ""))))
    assert lines and lines[0].startswith("L1 Grips: RH row")
