"""The FAST section before the arioso (docs/Tier3_Design/toccata.md S6s): its length (planner.fast_plan.fast_bars), its
one subject's forms, turns and liquidation (fast_plan), its subject chosen where it plays
(composition_model.sectional_fast), and the `fast_arioso` layout (composition_model.sectional_layout), each rule with
fixtures it must reject."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import ResolvedBrief
from composition_model.sectional_body import body_areas
from composition_model.sectional_fast import _best
from composition_model.sectional_layout import piece_layout
from planner.body_draw import draw_body
from planner.body_witnesses import load_body_witnesses
from planner.cell_rows import CellRow, Line
from planner.arioso_plan import keeps
from planner.fast_plan import FAST_BARS, carriers, devices, draw_order, fast_bars, fast_roles, forms, subjects
from planner.idea_kinds import COUNTER, kind_cells
from planner.opening_witnesses import opening_witnesses_path
from planner.rhythm_devices import BROADENED, PLAIN

_F = Fraction
_EMPTY: Line = Line((), ())
_RUN: Line = Line(tuple(_F(k, 16) for k in range(8)), (0, 2, 2, 1, -1, -2, -2, 3))


def _witnesses():
    return load_body_witnesses(opening_witnesses_path(named="manualiter_toccata/t2.yaml", source="test"))


def _subjects() -> tuple[CellRow, ...]:
    w = _witnesses()
    return subjects(w.cells, fast=w.fast_cells)


def _brief(*, idiom: str, seed: int, home: str = "Gm") -> ResolvedBrief:
    brief = ResolvedBrief.__new__(ResolvedBrief)
    for k, v in {"metre": (4, 4), "home_key": home, "seed": seed, "idiom": idiom, "genre": "capriccio",
                 "plan_models": "manualiter_toccata"}.items():
        object.__setattr__(brief, k, v)
    return brief


def _shape(cell: CellRow) -> tuple:
    return cell.top, cell.bass


def check_the_fast_section_is_one_of_bachs_short_lengths_and_deterministic() -> None:
    assert {fast_bars(seed=s) for s in range(1000, 1040)} == set(FAST_BARS) == {7, 8}
    assert fast_bars(seed=1005) == fast_bars(seed=1005)


def check_a_subject_exchanges_its_lines_and_a_leaping_bass_is_refused() -> None:
    """The critique's M2: a leaping bass keeps its part, so its answer would never put the figure in the bass."""
    w = _witnesses()
    pool = _subjects()
    counter = kind_cells(w.cells, COUNTER, fast=w.fast_cells)
    assert pool and all(c.exchanges for c in pool) and len(pool) < len(counter)
    leaper = CellRow(top=_RUN, bass=Line((_F(0), _F(1, 4)), (0, -12)), inner=_EMPTY, count=1, works=("t",))
    assert not leaper.exchanges and leaper not in subjects((), fast=(leaper,))
    with pytest.raises(AssertionError, match="exchange its outer lines"):
        forms(leaper)


def check_a_subjects_figure_runs_in_an_outer_line_never_only_inside() -> None:
    """S6s.5: a cell whose figure sits in the INNER line, its top sparse and its bass held, ran the fast section at
    half Bach's rate; it is refused, and the same figure in the top is admitted."""
    inner_figure = CellRow(top=Line((_F(1, 8), _F(3, 16), _F(1, 4)), (0, -2, 2)), bass=Line((_F(0),), (0,)),
                           inner=_RUN, count=9, works=("t",))
    outer_figure = CellRow(top=_RUN, bass=Line((_F(0),), (0,)), inner=_EMPTY, count=1, works=("t",))
    assert subjects((), fast=(inner_figure, outer_figure)) == (outer_figure,)
    assert all(max(len(c.top.onsets), len(c.bass.onsets)) >= 6 for c in _subjects())


def check_the_draw_order_is_the_pool_reordered_by_the_seed_heavier_first() -> None:
    pool = _subjects()
    order = draw_order(pool, seed=1003)
    assert sorted(map(id, order)) == sorted(map(id, pool)) and order == draw_order(pool, seed=1003)
    assert order != draw_order(pool, seed=1004)
    firsts = [draw_order(pool, seed=s)[0].count for s in range(200)]
    assert sum(firsts) / len(firsts) > sum(c.count for c in pool) / len(pool)
    with pytest.raises(AssertionError, match="counted cells"):
        draw_order((), seed=1)


def check_the_forms_are_the_subject_its_inversion_and_their_answers() -> None:
    s = CellRow(top=_RUN, bass=Line((_F(0), _F(1, 4)), (0, 2)), inner=_EMPTY, count=1, works=("t",))
    f = forms(s)
    assert f["S"] == s and f["I"].top.steps == tuple(-x for x in _RUN.steps)
    assert f["AS"].top == s.bass and f["AS"].bass == s.top
    assert f["AI"].bass.steps == tuple(-x for x in _RUN.steps)


@pytest.mark.parametrize("bars", [7, 8])
def check_no_bar_restates_one_of_the_three_before_even_exchanged(bars: int) -> None:
    """S6s.1 rule 3 (Bach's 0 of 7 and 0 of 8) and the critique's F1: bar b plays another pairing of forms than bars
    b-1..b-3, also with its two lines exchanged, the liquidation included; one subject throughout, every form WHOLE
    (S6s.7 cause 3: no fragment), the last half bar alone broadened where it can be."""
    s = _subjects()[0]
    halves = fast_roles(s, bars=bars, turn_devices=(PLAIN, PLAIN))
    assert len(halves) == 2 * bars and not any(r.kind == "fragment" for r in halves)
    f = forms(s)
    swap = {"S": "AS", "AS": "S", "I": "AI", "AI": "I"}
    names = {v: k for k, v in f.items()}
    whole = [names[r.cell] for r in halves[:-1]]          # the last half bar may be broadened
    assert halves[-1].kind in ("broadened", "answer", "cell", "variant")
    pairs = [(whole[2 * b], whole[2 * b + 1]) for b in range(bars - 1)]
    for b in range(1, bars - 1):
        for k in range(1, min(3, b) + 1):
            back = pairs[b - k]
            assert pairs[b] != back and pairs[b] != (swap[back[0]], swap[back[1]]), (b, k)
    assert all(set(r.alternates) == set(f.values()) for r in halves)
    assert [n in ("AS", "AI") for n in whole] == list(carriers(bars=bars)[:-1])


def check_the_turns_devices_keep_every_attack_and_never_broaden() -> None:
    """S6s.7 cause 1: a device that drops or spreads the figure's attacks (BROADENED doubled Gm's gaps, 8 -> 4) is never
    a turn's; every turn device keeps every attack of both outer lines in every form."""
    for s in _subjects()[:60]:
        for d in devices(s, seed=1005):
            assert d != BROADENED and all(keeps(d, form) for form in forms(s).values()), (d, s.works)
        outer: int = len(s.top.onsets) + len(s.bass.onsets)
        for r in fast_roles(s, bars=8, turn_devices=devices(s, seed=1005))[:-1]:
            assert len(r.cell.top.onsets) + len(r.cell.bass.onsets) >= outer, (r.kind, s.works)


def check_a_fast_section_outside_two_turns_and_a_short_liquidation_is_refused() -> None:
    s = _subjects()[0]
    for bars in (6, 9):
        with pytest.raises(AssertionError, match="two turns"):
            fast_roles(s, bars=bars, turn_devices=(PLAIN, PLAIN))


def check_the_second_turn_takes_another_device_where_one_applies() -> None:
    for s in _subjects()[:40]:
        first, second = devices(s, seed=1005)
        assert first != second or first == PLAIN, (first, second)


def check_the_best_is_the_first_whole_scorer_else_the_highest_the_earlier_on_a_tie() -> None:
    a, b, c = (CellRow(top=Line((_F(0),), (0,)), bass=_EMPTY, inner=_EMPTY, count=n, works=("t",)) for n in (1, 2, 3))
    scores = {1: 3, 2: 5, 3: 5}
    assert _best((a, b, c), score=lambda x: scores[x.count], whole=5) == (b, 5)
    assert _best((a, b, c), score=lambda x: scores[x.count], whole=6) == (b, 5)
    with pytest.raises(AssertionError, match="empty pool"):
        _best((), score=lambda x: 0, whole=1)


@pytest.mark.parametrize("seed", [1003, 1005])
def check_the_fast_arioso_body_is_a_home_fast_section_then_the_ariosos_areas(seed: int) -> None:
    fast = piece_layout(brief=_brief(idiom="fast_arioso", seed=seed))
    slow = piece_layout(brief=_brief(idiom="arioso", seed=seed))
    n = fast_bars(seed=seed)
    assert fast.slow_start == fast.body_start + n and fast.arioso_start == fast.slow_start
    assert slow.slow_start is None and slow.arioso_start == slow.body_start
    assert fast.areas[0].key == "Gm" and fast.areas[0].start_bar == fast.body_start and fast.areas[0].bars == n
    row = draw_body(named="manualiter_toccata/t2.yaml", genre="capriccio", metre=(4, 4), seed=seed)
    assert fast.areas[1:] == body_areas(row=row, home="Gm", start_bar=fast.slow_start)
    assert fast.body_bars == slow.body_bars + n and fast.chordal_end == slow.chordal_end + n


def check_every_other_idiom_has_no_fast_section() -> None:
    for idiom in ("chordal", "arioso", "imitation"):
        assert piece_layout(brief=_brief(idiom=idiom, seed=1005)).slow_start is None, idiom
