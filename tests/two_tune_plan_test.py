"""The two-tune table and draw (docs/Tier3_Design/scarlatti_two_tunes.md S5.1, S14; `planner.two_tune_load`,
`planner.two_tune_plan`) on a hand-built table and figuration spans in 3/8. Must-reject first: a malformed table, a
measured row that is no two-tune figure, spans too short to carry his rates; then the draw's contract -- at least his
rates (topics, bars in topics, restated topics), each topic inside a span, never on its landing bar nor beside another
topic, in even 16ths -- and a return carrying its source's topic whole, never a new one."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain_figure_plan import FIGURE_FREE, FIGURE_STATE, FigurePlan
from planner.two_tune_load import parse_two_tunes
from planner.two_tune_plan import draw_two_tunes
from planner.two_tune_shape import targets

_E8, _S16 = Fraction(1, 8), Fraction(1, 16)
_ROWS = {"pair_sequence": [[True, False, -2, -1, 0, 5]], "arpeggio": [[False, False, 2, 1, 0, 4]],
         "pedal": [[True, False, 2, 1, 3, 3]], "chord_stepping": [[True, False, 4, -1, 0, 2]]}


def _raw(**over) -> dict:
    raw = {"corpus_stamp": {}, "bars_total": 40, "starts": 2, "topic_bars": 6, "bars": [2], "statements": [1, 2],
           "shifts": [-1, 0], "rules": _ROWS}
    raw.update(over)
    return raw


def _plan(bars: int) -> FigurePlan:
    cell = (_E8, _E8, _E8)
    return FigurePlan(roles=(FIGURE_STATE,) * bars, cells=(cell,) * bars, shifts=(0,) * bars, lower_cells=(cell,) * bars)


def _topics(plan: FigurePlan) -> list[tuple[int, int]]:
    """(first bar, bars) of each topic in *plan*."""
    out: list[tuple[int, int]] = []
    for b, t in enumerate(plan.two_tunes):
        if t is not None and t.start:
            out.append((b, 1))
        elif t is not None:
            out[-1] = (out[-1][0], out[-1][1] + 1)
    return out


# --- must reject --------------------------------------------------------------------------------------------------

def check_a_malformed_table_is_refused() -> None:
    with pytest.raises(AssertionError):
        parse_two_tunes(raw={k: v for k, v in _raw().items() if k != "bars"}, source="t")
    with pytest.raises(AssertionError):
        parse_two_tunes(raw=_raw(starts=41), source="t")                     # more topic starts than bars
    with pytest.raises(AssertionError):
        parse_two_tunes(raw=_raw(topic_bars=1), source="t")                  # fewer topic bars than topics
    with pytest.raises(AssertionError):
        parse_two_tunes(raw=_raw(bars=[2, 0]), source="t")                   # a sample must ascend
    with pytest.raises(AssertionError):
        parse_two_tunes(raw=_raw(rules={**_ROWS, "pedal": [[True, False, 2, 1, 9, 3]]}), source="t")  # degree 9


def check_a_rule_with_no_two_tune_row_is_refused_at_the_draw() -> None:
    table = parse_two_tunes(raw=_raw(rules={**_ROWS, "pair_sequence": [[True, False, -1, -1, 0, 5]]}), source="t")
    with pytest.raises(AssertionError):
        for seed in range(40):                         # some seed draws the pair sequence, whose only row is a trill
            draw_two_tunes(plan=_plan(40), spans=((0, 20), (20, 20)), pairs=(), table=table, metre=(3, 8),
                           seed=seed)


def check_spans_too_short_for_his_rates_are_refused_never_short_changed() -> None:
    table = parse_two_tunes(raw=_raw(), source="t")
    with pytest.raises(AssertionError, match="cannot carry his two-tune rates"):
        draw_two_tunes(plan=_plan(40), spans=tuple((b, 1) for b in range(40)), pairs=(), table=table,
                       metre=(3, 8), seed=1)                             # every bar a span's landing bar
    with pytest.raises(AssertionError, match="cannot carry his two-tune rates"):
        draw_two_tunes(plan=_plan(40), spans=((0, 20), (20, 20)), pairs=((25, 5), (15, 35)), table=table,
                       metre=(3, 8), seed=1)                             # both spans hold a return


def check_a_cycle_of_returns_is_refused() -> None:
    table = parse_two_tunes(raw=_raw(), source="t")
    with pytest.raises(AssertionError, match="copy one another in a cycle"):
        draw_two_tunes(plan=_plan(40), spans=((0, 20), (20, 20)), pairs=((5, 25), (25, 5)), table=table,
                       metre=(3, 8), seed=1)                             # each the other's source: no first source
    with pytest.raises(AssertionError, match="copy one another in a cycle"):
        draw_two_tunes(plan=_plan(40), spans=((0, 20), (20, 20)), pairs=((5, 5),), table=table,
                       metre=(3, 8), seed=1)                             # a return of itself


def check_a_shift_sample_with_no_move_is_refused() -> None:
    table = parse_two_tunes(raw=_raw(statements=[4], shifts=[0]), source="t")
    with pytest.raises(AssertionError):              # every restatement literal: a third literal statement looms
        draw_two_tunes(plan=_plan(40), spans=((0, 40),), pairs=(), table=table, metre=(3, 8), seed=1)


# --- the draw ---------------------------------------------------------------------------------------------------------

def check_the_targets_are_his_rates_rounded_up() -> None:
    table = parse_two_tunes(raw=_raw(), source="t")
    goal = targets(table=table, bars=50)
    assert (goal.topics, goal.bars, goal.restated) == (3, 8, 2)  # 50 x 2/40 = 2.5; 50 x 6/40 = 7.5; 3 x 1/2 = 1.5


def check_a_piece_carries_at_least_his_rates_inside_its_spans() -> None:
    table = parse_two_tunes(raw=_raw(), source="t")
    spans = ((0, 6), (6, 9), (15, 12), (27, 13))
    landings = {f + n - 1 for f, n in spans}
    goal = targets(table=table, bars=40)
    for seed in range(30):
        plan = draw_two_tunes(plan=_plan(40), spans=spans, pairs=(), table=table, metre=(3, 8), seed=seed)
        found = _topics(plan)
        restated = sum(1 for b, n in found if n > 1 and plan.two_tunes[b + 1].restate is not None)
        assert len(found) >= goal.topics and sum(n for _b, n in found) >= goal.bars and restated >= goal.restated
        for b, n in found:
            assert any(f <= b and b + n <= f + s - 1 for f, s in spans), f"topic {b}+{n} crosses a span or lands"
            assert plan.two_tunes[b + n] is None and (b == 0 or plan.two_tunes[b - 1] is None)  # never beside one
        marked = [b for b, t in enumerate(plan.two_tunes) if t is not None]
        assert not landings & set(marked)
        assert all(plan.cells[b] == (_S16,) * 6 and plan.roles[b] == FIGURE_FREE for b in marked)


def check_a_restated_topic_says_its_figure_again_never_three_times_literally() -> None:
    table = parse_two_tunes(raw=_raw(statements=[4], shifts=[-1, 0, 0, 0, 0]), source="t")
    for seed in range(20):
        plan = draw_two_tunes(plan=_plan(40), spans=((0, 20), (20, 20)), pairs=(), table=table,
                              metre=(3, 8), seed=seed)
        for b, n in _topics(plan):
            topic = plan.two_tunes[b:b + n]
            assert topic[0].restate is None and all(t.restate is not None for t in topic[1:])
            shifts = [t.restate for t in topic[1:]]
            assert not any(a == x == 0 for a, x in zip(shifts, shifts[1:])), shifts


def check_a_return_carries_its_source_s_topics_whole_and_no_new_one() -> None:
    # bars 20-39 return bars 0-19: every topic of the source is the return's, bar for bar, and the return has no other;
    # a return of the return (bars 40-59) carries the same
    table = parse_two_tunes(raw=_raw(), source="t")
    pairs = tuple((20 + k, k) for k in range(20)) + tuple((40 + k, 20 + k) for k in range(20))
    for seed in range(10):
        plan = draw_two_tunes(plan=_plan(60), spans=((0, 20), (20, 20), (40, 20)), pairs=pairs, table=table,
                              metre=(3, 8), seed=seed)
        assert any(t is not None for t in plan.two_tunes[:20])
        assert plan.two_tunes[20:40] == plan.two_tunes[:20] == plan.two_tunes[40:60]


def check_a_topic_a_return_would_copy_in_part_is_never_placed() -> None:
    # the return copies only bars 0-9 of the source span (its own span 20-29); a topic across bar 9/10 would reach the
    # return in part, so every topic lies wholly inside or outside the copied bars
    table = parse_two_tunes(raw=_raw(), source="t")
    pairs = tuple((20 + k, k) for k in range(10))
    for seed in range(20):
        plan = draw_two_tunes(plan=_plan(40), spans=((0, 20), (20, 10), (30, 10)), pairs=pairs, table=table,
                              metre=(3, 8), seed=seed)
        assert plan.two_tunes[20:30] == plan.two_tunes[:10]
        assert not (plan.two_tunes[9] is not None and plan.two_tunes[10] is not None
                    and not plan.two_tunes[10].start), "a topic straddles the copied bars"
