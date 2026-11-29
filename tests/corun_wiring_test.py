"""The co-run WIRED end to end (stage A3b, `output/nvoice_parts/a3b/design.md` S2-S4): on a real plan of the prelude at
seed 1 (Bb_1, BWV 860's swell, the design's C F C F panel b20-23) from the plan prefix through the register plan and
fill 2, and the wiring's must-rejects on hand-built inputs.

- the break plan realises the swell over b20-23; the owner schedule holds v0 there, cause `swell`, co-owner v1;
- the co-run stamp re-stamps those spans: family `spun_corun`, no peer grammar, relief the C bars (b20, b22), the
  material C F C F, rising, every admissible derivation;
- the register pins one seat per co-run bar; fill 2 writes the co-runner's windows -- running in the C bars, walking
  (every duration doubled) in the F bars, its first note the first window's root at the register seat, which the
  peer before the turn read as its known successor;
- no phrase end is planned strictly inside the turn.

MUST REJECT: a panel the spans do not tile (`stamp_corun`); a co-run turn pinned without a metre; a phrase end on a
turn's last bar whose approach leaves one running bar (`phrase_breath_suit._corun_crowded`); a known successor read
across a gap or by a non-dialogue predecessor (`corun_known`); a preset co-run cause outside the closed set, and a
`co_run_causes` value that is not a list of distinct names.
"""
import dataclasses
import functools

import pytest

from common.constants_figuration import FIGURE_FAMILY_CORUN, FIGURE_FAMILY_DIALOGUE
from common.constants_texture import OWNER_CAUSE_SWELL
from common.domain_break_plan import BreakPlan, PlannedEvent, SwellOutcome
from common.domain_line_plan import LinePlan
from common.testing.spun_plans import SpunPlan, plan_prefix
from planner.phrase_breath_suit import _corun_crowded
from planner.register_driver_step import attach_register_plan
from planner.spun_corun_known import corun_first_midi, corun_known
from planner.spun_lines import plan_spun_lines
from planner.texture_corun import stamp_corun
from planner.texture_preset_load import _co_run_causes, load_texture_preset
from realizer.spun_plan_trace import plan_lines
from tracer import NULL_TRACER

_PANEL = (20, 4)
_C_BARS, _F_BARS = (20, 22), (21, 23)


@functools.cache
def _bb1() -> SpunPlan:
    return plan_prefix(genre="prelude", seed=1)


@functools.cache
def _filled():
    p = _bb1()
    planned = attach_register_plan(plan=p.plan, scoring=p.scoring, brief=p.brief, tracer=NULL_TRACER,
                                   final_request=None)
    return plan_spun_lines(plan=planned, scoring=p.scoring, brief=p.brief)


def _corun_spans(plan):
    return [f for f in plan.figurations if f.figure_family == FIGURE_FAMILY_CORUN]


def check_the_swell_is_realised_and_its_turn_held() -> None:
    plan = _bb1().plan
    assert plan.break_plan.swell == SwellOutcome(realised=True, panel=_PANEL, member="BWV 860", why="realised")
    turn = plan.owner_schedule.turn_at(bar=_PANEL[0])
    assert (turn.start, turn.bars, turn.owner, turn.cause, turn.co_owner) == (20, 4, 0, OWNER_CAUSE_SWELL, 1), turn


def check_the_corun_stamp() -> None:
    spans = _corun_spans(_bb1().plan)
    assert [b for s in spans for b in range(s.start_bar, s.start_bar + s.bars)] == list(range(20, 24))
    for s in spans:
        assert s.peer_grammar is None and s.relief_bars == frozenset(b for b in _C_BARS if b in range(
            s.start_bar, s.start_bar + s.bars)), s.start_bar
        material = s.texture.corun
        assert (material.pace, material.direction, material.shape) == (
            ("C", "F", "C", "F"), 1, "outline"), material   # Bb_1's member, BWV 860, OUTLINES (A3b.3)
        # direction: off the planned runner seats; the 2026-10-09 re-mine (DCML S6) turned it from +1 to -1, and 674f1f875
        # (2026-11-28, degree weights: minor-key triads that are major cost less) re-drew seed 1's walk, so +1 again
        assert s.texture.principal == 1 and s.texture.runner == 0


def check_fill_2_writes_the_corunner_at_the_pace() -> None:
    plan = _filled()
    door = _corun_spans(plan)[0].gait_variant.line_plan[1]
    cell = _corun_spans(plan)[0].spun_cell
    for bar in _C_BARS + _F_BARS:
        windows = [w for (b, _w), w in door.items() if b == bar]
        notes = [n for w in windows for n in w.notes]
        assert windows and all(w.line.family == FIGURE_FAMILY_CORUN and w.line.solver == "planned" for w in windows)
        unit = 2 * cell.durations[0] if bar in _F_BARS else cell.durations[0]
        assert all(d <= unit for _o, d, _m, _g in notes) and any(d == unit for _o, d, _m, _g in notes), (bar, notes)
    first = min(n for (b, _w), w in door.items() if b == _PANEL[0] for n in w.notes)
    p = _bb1()
    assert first[2] == corun_first_midi(spec=_corun_spans(plan)[0], plan=plan, scoring=p.scoring, metre=p.brief.metre)


def check_no_phrase_end_falls_inside_the_turn() -> None:
    sites = _bb1().plan.breath_plan
    considered = {e.bar for e in sites.ends}
    assert not considered & {20, 21, 22}, considered


def check_a_panel_the_spans_do_not_tile_is_refused() -> None:
    p = _bb1()
    plan = p.plan
    broken = BreakPlan(member="BWV 860", events=(PlannedEvent(kind="swell", bar=22, run=4),),
                       swell=SwellOutcome(realised=True, panel=(20, 40), member="BWV 860", why="realised"))
    with pytest.raises(AssertionError, match="is not tiled exactly by elaborate spun spans"):
        stamp_corun(spans=list(plan.figurations), break_plan=broken, bar_seats={}, grid=plan.harmonic_grid,
                    metre=p.brief.metre, schedule_type=p.brief.schedule_type)


def check_a_crowded_last_bar_end_is_refused() -> None:
    spans = {b: s for s in _corun_spans(_bb1().plan) for b in range(s.start_bar, s.start_bar + s.bars)}
    assert _corun_crowded(bar=23, approach_bar=22, spans=spans) is None, "two bars of the turn run before b22"
    assert "inside the co-run b20-23" in _corun_crowded(bar=23, approach_bar=21, spans=spans)
    plain = next(f for f in _bb1().plan.figurations if f.figure_family == FIGURE_FAMILY_DIALOGUE)
    assert _corun_crowded(bar=plain.start_bar, approach_bar=plain.start_bar, spans={plain.start_bar: plain}) is None


def check_a_known_successor_needs_an_adjacent_peer() -> None:
    p = _bb1()
    plan = _filled()   # the register's lanes seat the co-run's first note
    spans = sorted(plan.figurations, key=lambda f: f.start_bar)
    nxt = next(f for f in spans if f.figure_family == FIGURE_FAMILY_CORUN)
    before = next(f for f in spans if f.start_bar + f.bars == nxt.start_bar)
    known = corun_known(spec=before, nxt=nxt, plan=plan, scoring=p.scoring, metre=p.brief.metre)
    assert (known is None) == (before.figure_family != FIGURE_FAMILY_DIALOGUE), (before.figure_family, known)
    gapped = dataclasses.replace(before, figure_family=FIGURE_FAMILY_DIALOGUE, start_bar=before.start_bar - 1)
    assert corun_known(spec=gapped, nxt=nxt, plan=plan, scoring=p.scoring, metre=p.brief.metre) is None
    other = dataclasses.replace(before, figure_family="spun_gesture", texture=None)
    assert corun_known(spec=other, nxt=nxt, plan=plan, scoring=p.scoring, metre=p.brief.metre) is None


def check_a_preset_co_run_cause_outside_the_set_is_refused() -> None:
    preset = load_texture_preset(name="runner_companions_2v")
    assert preset.co_run_causes == frozenset({"swell"})
    assert load_texture_preset(name="arch_2v").co_run_causes == frozenset()
    with pytest.raises(AssertionError, match="name a cause outside the co-run causes"):
        dataclasses.replace(preset, co_run_causes=frozenset({"stretto"}))
    with pytest.raises(AssertionError, match="must be a list of distinct owner-cause names"):
        _co_run_causes(raw="swell", source="fixture")
    with pytest.raises(AssertionError, match="must be a list of distinct owner-cause names"):
        _co_run_causes(raw=["swell", "swell"], source="fixture")


def check_each_corun_window_carries_its_provenance_and_the_trace_states_it() -> None:
    """Design S3.8, D003: a co-run window's LinePlan names its statements at the register seat and the turn's choice;
    the plan trace states it, `corun b20 w0 v1 C <derivation> seat <pitch>`. MUST REJECT: provenance on a non-co-run
    window, and a co-run window without it."""
    plan = _filled()
    door = _corun_spans(plan)[0].gait_variant.line_plan
    window = door[1][(20, 0)]
    assert window.line.statement is not None and window.line.corun.startswith("C ")
    assert window.line.statement.seat_midi == window.notes[0][2], "every statement opens on its window's root"
    lines = plan_lines(windows={1: {(20, 0): window}})
    assert lines[0].startswith("corun b20 w0 v1 C ") and " seat " in lines[0], lines
    with pytest.raises(AssertionError, match="a co-run window carries its statement and its choice"):
        LinePlan(family=FIGURE_FAMILY_DIALOGUE, solver="greedy",
                 statement=window.line.statement, corun="C outline solved")
    with pytest.raises(AssertionError, match="a co-run window carries its statement and its choice"):
        LinePlan(family=FIGURE_FAMILY_CORUN, solver="greedy")
