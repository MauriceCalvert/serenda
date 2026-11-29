# lawcheck: M008 analysis tool -- S1.3's dark reporter, the PLAN layer: per plan it re-solves HEAD's own register chain four ways (HEAD; S13 = HEAD's candidates + A1; the render-set diagnostics SET and SET13), follows each with the later windows, the ledger and the report-only validator, records a refusal, and joins the four per spun chord window with HEAD's render seats and the runner roots
"""nvoice_s1_3_plan -- S1.3's dark reporter, the PLAN layer: the walk's seat under plan-hard clearance, per plan and per
spun chord window, before any src reads it (prelude_voices.md sec 10 S1.3 "Build", its first step).

ONE CHAIN, FOUR SOLVES (`solves`). HEAD's own `build_dp_spans` over the plan `nvoice_plan_read.plan_read` built, and
three chains that differ only in the spun walk bars (`dataclasses.replace`; every pedal walk bar and every imitative
span is HEAD's own object):
  head   HEAD's spans unchanged -- asserted to reproduce the plan's own script (`plan.register_script`) where no ladder
         rung fired, and its ladder entry line, or this solve is not `run_register_plan`'s;
  s13    S1.3 AS IT IS TO BE BUILT: each spun walk span exactly as `figuration_bars` builds it (HEAD's reach-window
         candidates, home and windows), its own C29 apex hook composed with A1 (`compose_admissible(span.admissible,
         principal_runner_hook)`) -- the migration changes mechanism only (S5 (C));
  set    DIAGNOSTIC: the walk re-seated on the render's compass set (`render_set_walk`), the apex hook rebuilt over the
         new windows -- the widening the design first named and S1.3 measured and REJECTED (it moved walks with no
         clearance reason on approved seeds);
  set13  DIAGNOSTIC: the render set with apex + A1, the rejected S1.3.
Each is followed exactly as `register_ladder.apply_ladder`'s loop follows a solve: `assemble_script`,
`with_later_windows`, `build_seam_ledger`, `validate_register_plan(report_only=True)`. The solve is the one place an
AssertionError is caught: a refusal (the solver's empty-admissible L030 assert) is COUNTED, with every span the hooks
leave empty and the rows its nodes fail (`refusal_record`); anything else re-raises as a defect.

PER SPUN CHORD WINDOW (`window_row`; every window `register.chord_window.bar_windows` yields):
  runner_root         `runner_roots` (the figure root A1 judges against); fig_parity: it equals the PLANNED root the
                      support seat clears at this window (`planned_runner_root`, the line-plan door's; design sec 4.7's
                      parity (a), w>=1 included -- one accessor since figure memory's M1.2, figure_memory.md S3.4);
  head_seat/lo/hi     the plan's own lane (`plan.register_script`, w>=1 from `later`); render_seat: the support HEAD
                      seats there (`planned_support_seat`, the re-octave census (i) counts);
  s13_seat/lo/hi, s13_render_seat   S13's lane and the support the seat rule would seat aimed at it
                      (`planned_support_seat_at`);
                      render_pick_is_lane: that pick IS the lane (parity (b));
  head_passes_a1      HEAD's seat, judged by the A1 hook on HEAD's own w=0 seat, passes this window's row;
  s13_moved (the lane moved), s13_sounding_moved (the render seat moved), lane_only (the lane moved, the sound did not);
  class (`move_class`), why S13's lane differs from HEAD's, read in order: `derived` (w>=1: its aim moved),
                      `a1_source` (HEAD's seat fails A1 here), `continuity` (the DP chose another of HEAD's seats);
  head_set_a1_empty   HEAD's candidates hold no seat passing this window's A1 row where the render set holds one --
                      the parity the render set was wanted for ("infeasible in the plan exactly when the render would
                      relax"); a later window's row never differs between the sets (its clearing set is the render's);
  set_/set13_seat, _moved, _sounding_moved, _edge   the diagnostics' lanes; edge: w=0, a seat outside HEAD's set.
PER PLAN (`plan_summary`): HEAD's refusal if the plan did not build; per solve its refusal, validator violations, the
script regime's ladder entry on them, and `_body_floor` (the close's floor) beside the one HEAD stamped; the window
counts; the P4-approved flag the reporter passes.

PRIVATE CROSS-MODULE READS (engine code no tool may restate): `register_spun_support_seats.WALK_REACH` and `register_script_costs.apex_hook`
(the walk's reach and C29's hook, rebuilt over the diagnostics' windows), `register_driver_step._body_floor` (the
close handover's floor).

A PRE-S1.3 INSTRUMENT: `assert_not_landed` refuses to run once the span builder wires A1 (S1.3's B1) -- then there is
no HEAD solve left to measure the move from.
"""
from __future__ import annotations

import dataclasses
import functools
import re
from types import MappingProxyType
from typing import Mapping, Sequence

import plan_census_ladder as ladder
import planner.register_script_costs_spans as span_builder
from common.domain import FigurationSpec, FormalPlan, HarmonicSlot, Scoring
from common.domain_register import BarWindow, RegisterEvent, RegisterScript
from common.domain_register_ledger import PAIR_CLASS_PRINCIPAL_RUNNER
from common.domain_span_texture import SpanTexture
from nvoice_plan_read import DONE, PlanRead, raised_at
from plan_census_seats import tacet
from planner.plan_invariants_register import validate_register_plan
from planner.register_driver_step import _body_floor
from planner.register_events import classify_events
from planner.register_frame_load import load_register_frame
from planner.register_later_windows import with_later_windows
from planner.register_ledger_build import build_seam_ledger
from planner.register_rank_bounds import ReachBounds, reach_bounds_by_voice
from planner.register_principal_clearance import Hook, compose_admissible, principal_runner_hook, runner_roots
from planner.register_script_costs import DPSpan, clamped_home, seat_windows, walk_home_centre
from planner.register_script_costs_spans import build_dp_spans
from planner.register_spun_support_seats import WALK_REACH
from planner.register_script_costs import apex_hook as _apex_hook
from planner.register_script_solve import assemble_script, solve_placements
from register.chord_window import bar_windows
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import planned_runner_root, planned_support_seat, planned_support_seat_at, support_seats
from theory.grid_harmony import slot_at

HEAD, S13, SET, SET13 = "head", "s13", "set", "set13"
SOLVES = (HEAD, S13, SET, SET13)
DIAGNOSTICS = (SET, SET13)          # the rejected render-set widening, measured and never built
A1_SOURCE, CONTINUITY, DERIVED = "a1_source", "continuity", "derived"
CLASSES = (A1_SOURCE, CONTINUITY, DERIVED)
EMPTY_SPAN = "have NO admissible seat"   # the head of register_script_solve._states' L030 assert, after the bars
_A1_ROW = re.compile(rf"{PAIR_CLASS_PRINCIPAL_RUNNER} v(\d+)/v(\d+) bar (\d+) w(\d+)")   # the hook's row name


@dataclasses.dataclass(frozen=True)
class WalkBar:
    """One spun walk bar: its span's spec and planned texture (the walk its principal, the figure its runner), its
    first chord window's slot, its span's runner roots."""
    spec: FigurationSpec
    texture: SpanTexture
    slot: HarmonicSlot
    runners: Mapping[tuple[int, int], int]
    n_windows: int


@dataclasses.dataclass(frozen=True)
class Solved:
    """One solve of one chain: its spans, and its script and validator report -- or, refused, the refusal."""
    spans: tuple[DPSpan, ...]
    script: RegisterScript | None
    violations: tuple[str, ...] | None
    refusal: Mapping[str, object] | None


@dataclasses.dataclass(frozen=True)
class Solves:
    """One plan's four solves (`SOLVES`) over HEAD's own chain."""
    read: PlanRead
    walks: Mapping[int, WalkBar]
    by_name: Mapping[str, Solved]


# -- the chains ------------------------------------------------------------------------------------------------------

def walk_bars(plan: FormalPlan, scoring: Scoring) -> dict[int, WalkBar]:
    """Every bar of every spun span (`spun_cell` set) -- the bars whose walk the render seats against a runner."""
    out: dict[int, WalkBar] = {}
    for spec in (spec for spec in plan.figurations if spec.spun_cell is not None):
        texture = texture_of(spec=spec)
        runners = runner_roots(spec=spec, grid=plan.harmonic_grid, bar_length=plan.bar_length)
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            windows = bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)
            slot = slot_at(grid=plan.harmonic_grid, onset=(bar - 1) * plan.bar_length)
            assert bar not in out and slot == windows[0].slot, (
                f"S1.3 reporter: spun bar {bar} is claimed twice, or its first chord window is not the slot "
                f"figuration_bars reads -- the walk bars are not one chain")
            out[bar] = WalkBar(spec=spec, texture=texture, slot=slot, runners=runners, n_windows=len(windows))
    return out


def a1_hook(walk: WalkBar, *, bar: int, plan: FormalPlan, scoring: Scoring) -> Hook:
    return principal_runner_hook(spec=walk.spec, scoring=scoring, bar=bar, grid=plan.harmonic_grid,
                                 bar_length=plan.bar_length, runners=walk.runners)


def render_set_walk(walk: WalkBar, *, bar: int, scoring: Scoring) -> tuple[tuple[int, ...], int, dict]:
    """DIAGNOSTIC: (candidates, home seat, windows) of a spun walk bar on the render's compass set -- `support_seats`
    at its first chord window, windowed by `seat_windows` at `WALK_REACH`, the walk home clamped into it by
    `voice_candidates`' own `clamped_home` -- the widening S1.3 rejected."""
    inst = scoring.assignments[walk.texture.principal]
    candidates = tuple(midi for _octave, midi in support_seats(slot=walk.slot, frame_key=walk.spec.from_key,
                                                               sup_inst=inst, bar=bar))
    home = clamped_home(home_centre=walk_home_centre(spec=walk.spec), reach=WALK_REACH, candidates=candidates)
    return candidates, home, seat_windows(candidates=candidates, reach=WALK_REACH, inst=inst)


def _walk_of(span: DPSpan, walk: WalkBar) -> tuple[int, int]:
    bar, voice = span.bars[0], walk.texture.principal
    assert span.bars == (bar,) and span.voices == (voice,) and span.admissible is not None, (
        f"S1.3 reporter: HEAD's span at bar {bar} seats {span.voices} over {span.bars} with hook {span.admissible}, "
        f"not the walk v{voice} of one bar under C29's apex hook -- register_script_costs_spans.figuration_bars moved")
    return bar, voice


def s13_span(span: DPSpan, walk: WalkBar, *, plan: FormalPlan, scoring: Scoring) -> DPSpan:
    """S1.3: HEAD's own walk span of one spun bar, its apex hook composed with A1 -- nothing else changed."""
    bar, _voice = _walk_of(span, walk)
    return dataclasses.replace(span, admissible=compose_admissible(
        span.admissible, a1_hook(walk, bar=bar, plan=plan, scoring=scoring)))


def set_span(span: DPSpan, walk: WalkBar, *, plan: FormalPlan, scoring: Scoring, a1: bool) -> DPSpan:
    """DIAGNOSTIC: the walk span on the render set, its apex hook rebuilt over the new windows, (*a1*) A1 after it."""
    bar, voice = _walk_of(span, walk)
    cands, home, windows = render_set_walk(walk, bar=bar, scoring=scoring)
    apex = _apex_hook(frame=plan.register_frame, voice=voice, bar=bar, window=windows)
    hook = compose_admissible(apex, a1_hook(walk, bar=bar, plan=plan, scoring=scoring)) if a1 else apex
    return dataclasses.replace(span, candidates={voice: cands}, home_seat={voice: home}, window={voice: windows},
                               admissible=hook)


def variant(name: str, spans: Sequence[DPSpan], walks: Mapping[int, WalkBar], *, plan: FormalPlan,
            scoring: Scoring) -> tuple[DPSpan, ...]:
    """HEAD's chain with every spun walk bar re-built for solve *name*; every other span is HEAD's own object."""
    build = {S13: s13_span, SET: functools.partial(set_span, a1=False), SET13: functools.partial(set_span, a1=True)}
    return tuple(build[name](span, walks[span.bars[0]], plan=plan, scoring=scoring)
                 if span.bars[0] in walks else span for span in spans)


def assert_not_landed() -> None:
    """S1.3 has landed when the span builder wires A1: `figuration_bars` reads `principal_runner_hook`, so its module
    binds the name. Then HEAD is the S13 chain and there is no move left to measure. The check is STRUCTURAL, never a
    probe of a span's hook: C29's apex hook runs first and reads the seat's window, so a probe seat must be one of the
    span's own candidates -- and on a plan whose candidates all clear the runner (the referent plan's do) no candidate
    can show the wiring, so a probe would read "not landed" and measure HEAD against itself."""
    assert not hasattr(span_builder, "principal_runner_hook"), (
        "S1.3 reporter: S1.3 has landed -- `register_script_costs` wires the A1 hook, so there is no HEAD solve left "
        "to measure the move from. A pre-S1.3 instrument: reproduce its artefact at its provenance commit "
        "(`0b3bb9343`)")


# -- the solves ------------------------------------------------------------------------------------------------------

def _empty_rows(span: DPSpan) -> list[str] | None:
    """The rows a hooked span's nodes fail when NONE passes (sorted, once each); None when one passes or no hook."""
    if span.admissible is None:
        return None
    assert len(span.voices) == 1, f"S1.3 reporter: a hooked span at bars {span.bars} seats {span.voices}, not one walk"
    (voice,) = span.voices
    verdicts = [span.admissible(MappingProxyType({voice: seat})) for seat in span.candidates[voice]]
    return sorted({row for rows in verdicts for row in rows}) if all(verdicts) else None


def refusal_record(spans: Sequence[DPSpan], exc: AssertionError) -> dict[str, object]:
    """A refusal: the raising line, and EVERY span the hooks leave empty with its rows (the solver names only the
    first). Anything but the empty-admissible refusal of the first such span is a defect, and stops the run."""
    message = str(exc)
    empty = [(span, rows) for span in spans for rows in [_empty_rows(span)] if rows is not None]
    assert EMPTY_SPAN in message and empty and f"bars {empty[0][0].bars} {EMPTY_SPAN}" in message, (
        f"S1.3 reporter: the solve refused with {message.splitlines()[:1]}, which is not the empty-admissible refusal "
        f"of the first span the hooks empty ({[span.bars for span, _rows in empty]}) -- a defect, never a count")
    return {"message_first_line": message.splitlines()[0], "raised_at": raised_at(exc),
            "spans": [{"bars": list(span.bars), "rows": rows} for span, rows in empty]}


def solve(spans: tuple[DPSpan, ...], *, read: PlanRead, events: tuple[RegisterEvent, ...],
          m4: ReachBounds) -> Solved:
    """One chain solved and followed as `apply_ladder`'s loop follows a rung: the later windows, the ledger, the
    report-only validator. A refusal is recorded, never raised."""
    plan, scoring = read.plan, read.scoring
    assert plan is not None and scoring is not None and plan.register_frame is not None
    try:  # lawcheck: L001 the reporter COUNTS S1.3 refusals across a population: the solver's empty-admissible L030 assert is a measured outcome here, recorded by refusal_record, which re-raises any other refusal as a defect; every other exception type propagates
        chosen = solve_placements(spans)
    except AssertionError as exc:
        return Solved(spans=spans, script=None, violations=None, refusal=refusal_record(spans, exc))
    script = with_later_windows(
        script=assemble_script(spans=spans, chosen=chosen, events=events, scoring=scoring, total_bars=plan.total_bars),
        figurations=plan.figurations, grid=plan.harmonic_grid, scoring=scoring, bar_length=plan.bar_length)
    # figurations=[]: the pre-S1.3 ledger this instrument measured carried no principal_runner rows (B1b adds them)
    ledger = build_seam_ledger(script=script, events=events, frame=plan.register_frame, scoring=scoring, m4_bounds=m4,
                               bar_length=plan.bar_length, figurations=[], grid=plan.harmonic_grid)
    violations = validate_register_plan(ledger=ledger, script=script, frame=plan.register_frame, scoring=scoring,
                                        bar_length=plan.bar_length, report_only=True)
    return Solved(spans=spans, script=script, violations=violations, refusal=None)


def solves(read: PlanRead) -> Solves:
    """A DONE plan's four solves over HEAD's own chain, HEAD's asserted to be `run_register_plan`'s."""
    plan, scoring, brief = read.plan, read.scoring, read.brief
    assert read.stage_reached == DONE and plan is not None and scoring is not None and brief is not None and (
        plan.register_frame is not None and plan.register_script is not None), (
        f"S1.3 reporter: {read.genre} seed {read.seed} reached {read.stage_reached!r} without a register frame and "
        f"script -- the population is the S0 census's, every plan of which carries a register plan")
    chain = dict(figurations=plan.figurations, entries=plan.entries, episodes=plan.episodes, grid=plan.harmonic_grid,
                 scoring=scoring, bar_length=plan.bar_length)
    events = classify_events(total_bars=plan.total_bars, **{k: v for k, v in chain.items() if k != "scoring"})
    head = build_dp_spans(frame=plan.register_frame, pair=read.pair, **chain)
    walks = walk_bars(plan, scoring)
    assert_not_landed()
    run = functools.partial(solve, read=read, events=events,
                            m4=reach_bounds_by_voice(artefact=load_register_frame(slice_name=brief.register_slice),
                                                         scoring=read.scoring))
    got = Solves(read=read, walks=walks, by_name={HEAD: run(head), **{
        name: run(variant(name, head, walks, plan=plan, scoring=scoring)) for name in SOLVES[1:]}})
    assert_head_is_the_plan(got)
    return got


def assert_head_is_the_plan(got: Solves) -> None:
    """HEAD's re-solve IS `run_register_plan`'s: its script is the plan's where no ladder rung fired, and its
    violations are the ones the plan's `R4 Ladder entry` line names."""
    plan, head = got.read.plan, got.by_name[HEAD]
    assert plan is not None and plan.register_script is not None and head.script is not None and (
        head.violations is not None), "S1.3 reporter: HEAD's own chain refused -- the plan it built cannot"
    assert ladder.rungs(got.read.trace) or (head.script.bars, head.script.later) == (
        plan.register_script.bars, plan.register_script.later), (
        f"S1.3 reporter: {got.read.genre} seed {got.read.seed}: no ladder rung fired, yet HEAD's re-solve is not the "
        f"plan's script -- this solve is not run_register_plan's")
    assert list(head.violations) == ladder.entry_list(got.read.trace), (
        f"S1.3 reporter: {got.read.genre} seed {got.read.seed}: HEAD's violations {list(head.violations)} are not "
        f"the plan's ladder entry {ladder.entry_list(got.read.trace)}")


# -- the rows --------------------------------------------------------------------------------------------------------

def a1_failed_windows(rows: Sequence[str], *, bar: int) -> set[int]:
    """The windows an A1 verdict names: every row must read as the hook's own row for *bar*."""
    out: set[int] = set()
    for row in rows:
        match = _A1_ROW.fullmatch(row)
        assert match is not None and int(match[3]) == bar, (
            f"S1.3 reporter: the A1 row {row!r} does not read as {_A1_ROW.pattern!r} for bar {bar} -- the hook's row "
            f"format moved: update this parser")
        out.add(int(match[4]))
    return out


def move_class(*, w: int, lane_moved: bool, head_passes_a1: bool) -> str | None:
    """Why S13's lane differs from HEAD's, read in order; None when it does not."""
    if not lane_moved:
        return None
    if w > 0:
        return DERIVED
    return CONTINUITY if head_passes_a1 else A1_SOURCE


def lane(script: RegisterScript | None, *, voice: int, bar: int, w: int, plan: FormalPlan) -> BarWindow | None:
    """A solve's lane for (voice, bar, w); None where the solve refused."""
    return None if script is None else script.window(voice=voice, bar=bar, bar_length=plan.bar_length,
                                                     onset=(bar - 1) * plan.bar_length, w=w)


def a1_empty(a1: Hook, *, voice: int, bar: int, w: int, head: Sequence[int], render: Sequence[int]) -> bool:
    """HEAD's candidates hold no seat passing window *w*'s A1 row, while the render set holds one."""
    def clears(seats: Sequence[int]) -> bool:
        return any(w not in a1_failed_windows(a1({voice: seat}), bar=bar) for seat in seats)
    return not clears(head) and clears(render)


def window_row(got: Solves, *, bar: int, w: int) -> dict[str, object]:
    """One spun chord window: the runner, HEAD's lane and render seat, S13's lane and why it moved, the parity, and
    the diagnostics' lanes."""
    plan, scoring, walk = got.read.plan, got.read.scoring, got.walks[bar]
    assert plan is not None and scoring is not None and scoring.formation is not None
    assert plan.register_script is not None
    texture, spec, voice = walk.texture, walk.spec, walk.texture.principal
    midi = key_pos_midi(spec.from_key)
    seat = dict(slot=bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)[w].slot, spec=spec,
                bar=bar, frame_key=spec.from_key, sup_inst=scoring.assignments[voice])
    fig, render = planned_runner_root(spec=spec, bar=bar, w=w), midi(planned_support_seat(**seat, w=w))
    lanes = {name: lane(solved.script, voice=voice, bar=bar, w=w, plan=plan) for name, solved in got.by_name.items()}
    picks = {name: None if got_lane is None else midi(planned_support_seat_at(**seat, w=w, sup_target=got_lane.target))
             for name, got_lane in lanes.items()}
    head, s13 = lanes[HEAD], lanes[S13]
    assert head is not None
    moved = {name: got_lane is not None and (got_lane.target, got_lane.lo, got_lane.hi) != (head.target, head.lo, head.hi)
             for name, got_lane in lanes.items()}
    head_cands = {s.bars[0]: s for s in got.by_name[HEAD].spans}[bar].candidates[voice]
    assert w or s13 is None or s13.target in head_cands, f"S1.3 reporter: bar {bar}: S13 seated off HEAD's own set"
    a1 = a1_hook(walk, bar=bar, plan=plan, scoring=scoring)
    passes = w not in a1_failed_windows(a1({voice: plan.register_script.bars[voice][bar - 1].target}), bar=bar)
    diagnostics = {f"{name}_{column}": value for name in DIAGNOSTICS for column, value in (
        ("seat", None if lanes[name] is None else lanes[name].target), ("moved", moved[name]),
        ("sounding_moved", picks[name] is not None and picks[name] != render),
        ("edge", None if w or lanes[name] is None else lanes[name].target not in head_cands))}
    return {"bar": bar, "window": w, "n_windows": walk.n_windows, "span_start": spec.start_bar,
            "lead_role": scoring.formation.label_of(spec.lead_part), "walk_voice": voice, "fig_voice": texture.runner,
            "solo": tacet(spec),
            "runner_root": walk.runners[(bar, w)], "fig_parity": fig == walk.runners[(bar, w)],
            "head_seat": head.target, "head_lo": head.lo, "head_hi": head.hi, "render_seat": render,
            "s13_seat": None if s13 is None else s13.target, "s13_lo": None if s13 is None else s13.lo,
            "s13_hi": None if s13 is None else s13.hi, "s13_render_seat": picks[S13],
            "render_pick_is_lane": None if s13 is None else picks[S13] == s13.target, "head_passes_a1": passes,
            "s13_moved": moved[S13], "s13_sounding_moved": picks[S13] is not None and picks[S13] != render,
            "lane_only": moved[S13] and picks[S13] == render,
            "class": move_class(w=w, lane_moved=moved[S13], head_passes_a1=passes),
            "head_set_a1_empty": a1_empty(a1, voice=voice, bar=bar, w=w, head=head_cands,
                                          render=render_set_walk(walk, bar=bar, scoring=scoring)[0]),
            **diagnostics}


# -- the plan --------------------------------------------------------------------------------------------------------

def _floor(script: RegisterScript | None, plan: FormalPlan, scoring: Scoring) -> int | None:
    """The close's body floor as the handover stamps it: `_body_floor` on the formation's FOUNDATION (K6, S39)."""
    assert scoring.formation is not None, (
        "the close floor is the formation's foundation's (the parts core's K6, S39), but this scoring carries none")
    return None if script is None else _body_floor(script=script, plan=plan, voice=scoring.formation.foundation())


def _count(rows: Sequence[Mapping[str, object]], column: str, value: object = True) -> int:
    return sum(1 for row in rows if row[column] == value)


def plan_summary(got: Solves, rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Per solve its refusal, violations, ladder entry and close floor; S13's window counts; the diagnostics'."""
    plan, scoring = got.read.plan, got.read.scoring
    assert plan is not None and scoring is not None
    final = max(plan.cadences, key=lambda c: c.bar) if plan.cadences else None   # the close handover's final
    floors = {name: _floor(solved.script, plan, scoring) for name, solved in got.by_name.items()}
    stamped = None if final is None else final.body_floor
    assert stamped is None or stamped == floors[HEAD], (
        f"S1.3 reporter: the plan stamped body floor {stamped} on its final, HEAD's script gives {floors[HEAD]}")
    return {"regime": ladder.regime(got.read), "head_rungs": ladder.rungs(got.read.trace),
            "refusals": {name: solved.refusal for name, solved in got.by_name.items()},
            "violations": {name: None if solved.violations is None else list(solved.violations)
                           for name, solved in got.by_name.items()},
            "ladder_entry": {name: bool(plan.figurations) and bool(solved.violations)   # the script regime's ladder
                             for name, solved in got.by_name.items()},
            "body_floor": {**floors, "stamped": stamped},
            "floor_changed": {name: floors[name] != floors[HEAD] for name in SOLVES[1:]},
            "spun_windows": len(rows), "classes": {c: _count(rows, "class", c) for c in CLASSES},
            "s13_moved": _count(rows, "s13_moved"), "s13_sounding_moved": _count(rows, "s13_sounding_moved"),
            "lane_only": _count(rows, "lane_only"), "head_set_a1_empty": _count(rows, "head_set_a1_empty"),
            "diagnostic": {name: {column: _count(rows, f"{name}_{column}") for column in ("moved", "sounding_moved",
                                                                                          "edge")}
                           for name in DIAGNOSTICS},
            "fig_parity_failed": _count(rows, "fig_parity", False),
            "render_pick_not_lane": _count(rows, "render_pick_is_lane", False)}


def measure_plan(read: PlanRead, *, approved: bool) -> tuple[dict[str, object], list[dict[str, object]]]:
    """One plan's summary and its spun windows' rows; a plan HEAD refused has its refusal and no rows."""
    head = {"genre": read.genre, "seed": read.seed, "key": None if read.brief is None else read.brief.home_key,
            "p4_approved": approved, "stage_reached": read.stage_reached,
            "head_refusal": None if read.refusal is None else dataclasses.asdict(read.refusal)}
    if read.stage_reached != DONE:
        return head, []
    got = solves(read)
    rows = [{"genre": read.genre, "seed": read.seed, "p4_approved": approved, **window_row(got, bar=bar, w=w)}
            for bar in sorted(got.walks) for w in range(got.walks[bar].n_windows)]
    return {**head, **plan_summary(got, rows)}, rows
