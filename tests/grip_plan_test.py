"""The grip plan's draw and its fit to the figure plan (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S6.4,
`planner.grip_plan`, `common.domain_grip_plan`, `FigurePlan.grips`)."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import random

import pytest

from common.domain_figure_plan import FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from common.domain_grip_plan import GripHabit, GripPlan, GripStyle
from common.domain_surface import SurfaceRecipe
from common.grip_eligibility import eligible_indices
from planner.figure_plan import figure_plan_for_piece
from planner.figure_plan_load import Share
from planner.grip_plan import draw_grip_plan, grip_body_bars, trace_grip_plan
from planner.grip_plan_load import GripRow, load_grip_plan
from planner.grip_plan_lower_load import load_lower_texture

_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_EIGHTHS: tuple[Fraction, ...] = (_E, _E, _E)
_RUN: tuple[Fraction, ...] = (_S,) * 6
_HABIT: GripHabit = GripHabit(stay=0.5, enter=0.5, rate=0.5, chain_bars=2, onsets=1, passages=1, redraws=0)
_STYLE: GripStyle = GripStyle(interval_by_role=(), shape_by_band=(), upper_kept=0.5, lower_kept=0.5,
                              shape_by_role_band=(), class_keep=())
_TABLE = load_grip_plan(slice_name="scarlatti_binary", metre=(3, 8))
_TEXTURE = load_lower_texture(slice_name="scarlatti_binary", metre=(3, 8))


def _grips(upper, lower, classes, lower_u=None, lower_keep=None, lower_restrike=None) -> GripPlan:
    us = tuple(tuple(0.5 for _k in g) for g in lower) if lower_u is None else lower_u
    keeps = tuple(tuple(0.5 for _k in g) for g in lower) if lower_keep is None else lower_keep
    again = (False,) * len(lower) if lower_restrike is None else lower_restrike
    return GripPlan(upper=upper, lower=lower, upper_class=classes, lower_u=us, lower_keep=keeps,
                    lower_restrike=again, upper_habit=_HABIT, lower_habit=_HABIT, grid=_E, shortest=_E, style=_STYLE)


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
        draw_grip_plan(table=table, texture=_TEXTURE, plan=_two_bar_plan((FIGURE_STATE, FIGURE_STATE)), bars=frozenset({0, 1}), seed=3)


_SPARSE_SEED: int = 1   # a seed whose FIRST walk enters nowhere in either hand (asserted below)


def check_a_sparse_row_on_a_short_chain_is_redrawn_until_it_grips() -> None:
    """Ruling D1: enter 0.2 over a two-bar chain misses entirely on its first walk (redraws >= 1 proves it) and is
    redrawn, the row kept, until each hand grips; the same seed gives the same plan, redraws included."""
    table = _forced(stay=Share(n=10, hits=5), enter=Share(n=10, hits=2), restate=Share(n=1, hits=0))
    plan = _two_bar_plan((FIGURE_STATE, FIGURE_STATE))
    g = draw_grip_plan(table=table, texture=_TEXTURE, plan=plan, bars=frozenset({0, 1}), seed=_SPARSE_SEED)
    assert g.upper_habit.redraws >= 1 and g.lower_habit.redraws >= 1
    assert g.upper_habit.onsets >= 1 and g.lower_habit.onsets >= 1
    assert (g.upper_habit.stay, g.upper_habit.enter) == (0.5, 0.2)          # the row drawn stays the same
    assert g == draw_grip_plan(table=table, texture=_TEXTURE, plan=plan, bars=frozenset({0, 1}), seed=_SPARSE_SEED)
    assert len(g.lower_u[0]) == len(g.lower[0]) and len(g.lower_u[1]) == len(g.lower[1])


def check_a_restated_bar_copies_the_bar_before_s_grips() -> None:
    """Enter always, stay never: the second bar grips only by restatement, copying the first bar's indices."""
    table = _forced(stay=Share(n=1, hits=0), enter=Share(n=1, hits=1), restate=Share(n=1, hits=1))
    g = draw_grip_plan(table=table, texture=_TEXTURE, plan=_two_bar_plan((FIGURE_STATE, FIGURE_RESTATE)), bars=frozenset({0, 1}),
                       seed=5)
    assert g.upper[0] and g.upper[1] == g.upper[0] and g.upper_class[1] == g.upper_class[0] == "third"
    assert g.lower[1] == ()                                             # the left hand restates nothing
    plain = draw_grip_plan(table=table, texture=_TEXTURE, plan=_two_bar_plan((FIGURE_STATE, FIGURE_STATE)), bars=frozenset({0, 1}),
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


# --- G3d.2 C1: the keep uniforms, the re-strike flags, the role table (design_g3d2.md S2.2, S4.2) -----------------

@pytest.mark.parametrize("lower_keep,why", [
    (((1.0,), ()), "keep uniforms"),          # outside [0, 1)
    (((0.2, 0.3), ()), "keep uniforms"),      # two for one left-hand grip onset
    (((), (0.4,)), "keep uniforms"),          # misaligned with `lower`
    (((0.2,),), "one entry per"),             # misaligned with the bars
])
def check_a_grip_plan_with_bad_keep_uniforms_is_refused(lower_keep, why: str) -> None:
    """REJECT (G3d.2 S2.2): one keep u in [0, 1) per left-hand grip onset, aligned with `lower`."""
    with pytest.raises(AssertionError, match=why):
        _plan(_grips(((), ()), ((1,), ()), ("", ""), lower_keep=lower_keep))


@pytest.mark.parametrize("lower,again,why", [
    (((0, 1), ()), (True,), "one entry per"),                  # another length than the bars
    (((1,), ()), (True, False), "re-strike on 1"),              # one left-hand grip cannot re-strike
    (((), ()), (False, True), "re-strike on 0"),
])
def check_a_grip_plan_with_a_bad_restrike_is_refused(lower, again, why: str) -> None:
    """REJECT (G3d.2 S4.2): a re-strike flag per bar, only on a bar of two or more left-hand grips; the twin on two
    grips is carried."""
    assert _plan(_grips(((), ()), ((0, 1), ()), ("", ""), lower_restrike=(True, False))).grips is not None
    with pytest.raises(AssertionError, match=why):
        _plan(_grips(((), ()), lower, ("", ""), lower_restrike=again))


@pytest.mark.parametrize("seed", [1, 7])
def check_the_keep_stream_is_its_own_and_moves_no_other(seed: int) -> None:
    """A005: the target uniforms are salt 937's stream exactly as before G3d.2, the keep uniforms salt 947's, one per
    left-hand grip onset in bar order; no bar re-strikes yet (C1)."""
    g = figure_plan_for_piece(slice_name="scarlatti_binary", metre=(3, 8), total_bars=44, seed=seed,
                              grip_bars=frozenset(range(2, 40))).grips
    n = sum(len(x) for x in g.lower)
    targets, keeps = random.Random(seed + 937), random.Random(seed + 947)
    assert [u for us in g.lower_u for u in us] == [targets.random() for _k in range(n)]
    assert [k for ks in g.lower_keep for k in ks] == [keeps.random() for _k in range(n)]
    assert not any(g.lower_restrike) and len(g.lower_restrike) == len(g.lower)


def _texture_style() -> GripStyle:
    return draw_grip_plan(table=_TABLE, texture=_TEXTURE, plan=_two_bar_plan((FIGURE_STATE, FIGURE_STATE)),
                          bars=frozenset({0, 1}), seed=1).style


def check_the_lower_target_reads_the_role_row_over_the_legal_shapes() -> None:
    """A root bass at 55-59 (70 grips) over {third, fifth, 5/3}: counts 33 / 18 / 10 of 61, so u below 33/61 targets a
    third and u at or above 51/61 a 5/3; a third-role bass at 48-54 (45 grips) over {octave, sixth, 6/3} (12 / 14 /
    12) targets the 6/3 above 26/38; a 6/4 is never targeted where it is not legal."""
    style = _texture_style()
    root = ("third", "fifth", "triad_53")
    assert [style.lower_target(role="root", band="55-59", u=u, legal=root) for u in (0.0, 0.55, 0.83, 0.84)] == [
        "third", "fifth", "fifth", "triad_53"]
    assert style.lower_target(role="third", band="48-54", u=0.7, legal=("octave", "sixth", "triad_63")) == "triad_63"
    assert all(style.lower_target(role="root", band="48-54", u=k / 10, legal=("octave", "fifth", "third")) != "triad_64"
               for k in range(10))


def check_a_sparse_role_cell_reads_its_band_row() -> None:
    """The empty seventh x 48-54 cell and the fifth-role bass below 48 (7 grips) read their band rows, so a target is
    drawn; a full cell reads its own row; a cell where no legal shape is measured targets nothing ("")."""
    style = _texture_style()
    assert style.lower_cell(role="seventh", band="48-54") == {s: n for b, s, n in style.shape_by_band if b == "48-54"}
    assert style.lower_cell(role="fifth", band="<48") == {s: n for b, s, n in style.shape_by_band if b == "<48"}
    assert style.lower_cell(role="root", band="<48")["octave"] == 135                 # 138 grips: its own row
    assert style.lower_target(role="seventh", band="48-54", u=0.0, legal=("octave", "third")) == "octave"
    assert style.lower_target(role="root", band="<48", u=0.5, legal=("triad_63",)) == ""


def check_a_target_uniform_outside_the_unit_interval_is_refused() -> None:
    """REJECT: the planner draws u in [0, 1)."""
    with pytest.raises(AssertionError, match="must lie in"):
        _texture_style().lower_target(role="root", band="55-59", u=1.0, legal=("third",))


def check_the_class_persistence_is_chance_corrected() -> None:
    """k_c = (kept / n - p_c) / (1 - p_c): octave 0.952, third 0.882, fifth 0.664, sixth 0.817, triad 0.690."""
    keep = dict(_texture_style().class_keep)
    assert {c: round(k, 3) for c, k in keep.items()} == {"octave": 0.952, "third": 0.882, "fifth": 0.664,
                                                         "sixth": 0.817, "triad": 0.690}


# --- G3d.2a: the left hand's passage cap (design_g3d2.md S3.4, ruling G-1) ------------------------------------------

def _long_plan(n: int) -> FigurePlan:
    return FigurePlan(roles=(FIGURE_STATE,) * n, cells=(_EIGHTHS,) * n, shifts=(0,) * n, lower_cells=(_EIGHTHS,) * n)


def _runs(gripped) -> list[int]:
    out, n = [], 0
    for g in gripped:
        n = n + 1 if g else 0
        if g:
            out.append(n)
    return out


@pytest.mark.parametrize("seed", [1, 2, 3])
def check_a_capped_row_never_walks_a_passage_over_its_longest_and_still_grips(seed: int) -> None:
    """A row with stay 0.99 and longest 3: no left-hand passage runs over 3 chain bars, the cap fires and is counted,
    and the hand still grips (D1); the right hand, uncapped (G-1), is the same plan with and without the cap."""
    table = _forced(stay=Share(n=100, hits=99), enter=Share(n=100, hits=99), restate=Share(n=1, hits=0))
    plan = _long_plan(40)
    capped = draw_grip_plan(table=table, texture=replace(_TEXTURE, rows_longest=(3,)), plan=plan,
                            bars=frozenset(range(40)), seed=seed)
    free = draw_grip_plan(table=table, texture=replace(_TEXTURE, rows_longest=(40,)), plan=plan,
                          bars=frozenset(range(40)), seed=seed)
    assert max(_runs(capped.lower)) <= 3 < max(_runs(free.lower)) and capped.lower_habit.onsets >= 1
    assert capped.lower_habit.longest == 3 and capped.lower_habit.capped >= 1 and free.lower_habit.capped == 0
    assert (capped.upper, capped.upper_class, capped.upper_habit) == (free.upper, free.upper_class, free.upper_habit)


def check_the_row_index_is_the_draw_choice_of_rows_made() -> None:
    """The row is drawn as an index so its longest can be read: `choice(range(n))` consumes the stream exactly as
    `choice(rows)` did, so every piece keeps its row."""
    for seed in range(50):
        a, b = random.Random(seed), random.Random(seed)
        assert _TABLE.lower.rows[a.choice(range(len(_TABLE.lower.rows)))] == b.choice(_TABLE.lower.rows)
        assert a.random() == b.random()
