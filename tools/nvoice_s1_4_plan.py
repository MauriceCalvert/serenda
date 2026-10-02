# lawcheck: M008 analysis tool -- S1.4's dark reporter, the PLAN layer: per plan it re-solves HEAD's own register chain three ways (HEAD; S14 = each T walk bar replaced by production's tacet node; the GAPLESS diagnostic = those bars deleted), follows each with the later windows, the ledger, the report-only validator and the presence rule, and joins them per scripted (voice, bar, window) with the solo blocks, their walk runs and the close's body floor
"""nvoice_s1_4_plan -- S1.4's dark reporter, the PLAN layer: what voiding a D.solo span's T walk does to the walk DP,
per plan and per scripted window, before any src reads it (prelude_voices.md sec 10 S1.4; the S1.4 build plan's
commit R).

THE T BARS (`tacet_bars`): bar -> T voice, read off each span's planned texture (`SpanTexture.tacet_parts`, its seats
with role T; at N=2 the one principal, which is the span's walk), asserted to be the bars of the owner schedule's
`solo` turns -- the one statement of which bars are solo (S1.0 C21). A BLOCK is a maximal run of T bars resting one
voice.

ONE CHAIN, THREE SOLVES (`solves`). HEAD's own `build_dp_spans` over the plan `nvoice_plan_read.plan_read` built,
and two chains that differ from it only at the T bars:
  head     HEAD's spans unchanged -- asserted to reproduce the plan's own script (`plan.register_script`) where no
           ladder rung fired, and its ladder entry line, or this solve is not `run_register_plan`'s;
  s14      S1.4 AS IT IS TO BE BUILT: each T bar's one-bar walk span replaced by production's tacet node for that
           bar (`register_script_costs_spans.tacet_nodes`, A007) -- voiceless, so no seam edge crosses the solo;
  gapless  DIAGNOSTIC: those spans deleted -- "no DPSpan for a non-runner" read literally, which joins the spans
           either side of a solo that is not the chain's tail (the build plan withdrew it, Q2; kept to show where
           it would differ, `gapless_equal`).
On a plan with no T seat both variants ARE HEAD's spans (asserted, `chains`), so HEAD's solve serves all three. Each
chain is followed exactly as `register_ladder.apply_ladder`'s loop follows a solve -- `assemble_script`,
`with_later_windows`, `build_seam_ledger`, `validate_register_plan(report_only=True)` -- and then read by the
presence rule (`planner.register_presence.presence_faults`). There is no `try`: voiding or deleting a node cannot
empty another, and a figuration span carries no `edge_admissible`, so any exception is a defect and propagates.
HEAD's presence faults must be EXACTLY one per (T voice, T bar) -- the walk S1.4 voids, the rule's built-in
falsifier (`assert_head_presence`), read off each fault's own seat.

THE WALK RUN (`walk_run`): HEAD's spans before a block, taken back along the CHAIN from the block's first T walk while
each shares a voice with the span after it, never into an earlier block. The solver prices an edge only between
consecutive spans that share a voice (`register_script_solve._edge_cost`), and a span sharing none with its
predecessor takes the same predecessor state whatever its own; S14's tacet node leaves the block's predecessor the
plain argmin of its table, so voiding a block's nodes can move its walk run and nothing before it. The run follows
the chain, not the bar numbers: a cadence has no span, so the walk either side of a mid-piece cadence is one run.
AFTER a block the voiceless node cuts the edge into the chain's next span; where that span shares the block's T voice
(the T voice walking on after the solo, directly or across a cadence) its own coupled run can move as well. Such a
move lies outside every walk run -- a hard stop, because S1.4's prediction rests on each block being the chain's tail
or followed by another voice's walk (the build plan's sec 0) -- unless it lies in a LATER block's walk run, which
classes it whichever block's voiding moved it.

PER SCRIPTED WINDOW of a plan with a T seat (`window_rows`; every (voice, bar, w) HEAD or S14 scripts): HEAD's and
S14's target/lo/hi (None = TACET), `moved`, `in_block`, `block_start` (the block the bar lies in or before),
`in_walk_run`, `bars_before_block`, `spun` (its span has a spun cell), `reseated` (moved, and S14 still scripts it:
the lane re-seated, not voided -- whether its SOUND moves is the render's, which this layer does not predict) and
`class` (`move_class`: in_block, walk_run, or outside_walk_run -- the last a hard stop).
PER PLAN (`plan_summary`): each block with its walk run, HEAD's seats inside it and at the bar before, and whether a
voice re-enters after it; the moves per class; per solve its violations (`reentry` rows apart), whether the script
regime would enter the ladder on them (the census's own `plan_census_ladder.regime`) and its presence faults;
`gapless_equal`; the gather event's bar; the tacet-to-sounding span boundaries (where S1.4 B2's re-entry event is
owed); the close's body floor per solve beside the one HEAD stamped, and the final's line-source `floor_walk` flag.
The floor reaches the close only on a floor-walk row, so the last two BOUND where the close can move; this layer
never predicts the close's rendered seat.

PRIVATE CROSS-MODULE READS (engine code no tool may restate): `register_driver_step._body_floor` (the close
handover's floor) and `close.close_append._final` (the final cadence, the one resolving last -- the close handover
takes its final by the same rule).

A PRE-S1.4 INSTRUMENT: `assert_not_landed` refuses to run now that the register step asserts presence (S1.4's B3,
landed) -- HEAD's own walk is tacet on every T seat and there is no move left to measure.
"""
from __future__ import annotations

import dataclasses
import functools
from typing import Callable, Mapping, Sequence

import plan_census_ladder as ladder
import planner.register_driver_step as step
from cadence.cadence_line_sources import row_source
from close.close_append import _final
from common.constants_texture import OWNER_CAUSE_SOLO
from common.domain import CadenceSpec, FigurationSpec, FormalPlan
from common.domain_register import BarWindow, RegisterEvent, RegisterScript, event_bar
from nvoice_plan_read import DONE, PlanRead
from planner.plan_invariants_register import validate_register_plan
from planner.register_driver_step import _body_floor
from planner.register_events import classify_events, tacet_reentries
from planner.register_frame_load import load_register_frame
from planner.register_later_windows import with_later_windows
from planner.register_ledger_build import build_seam_ledger
from planner.register_rank_bounds import ReachBounds, reach_bounds_by_voice
from planner.register_presence import PresenceFault, presence_faults
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import build_dp_spans, tacet_nodes
from planner.register_script_solve import assemble_script, solve_placements

HEAD, S14, GAPLESS = "head", "s14", "gapless"
SOLVES = (HEAD, S14, GAPLESS)
IN_BLOCK, WALK_RUN, OUTSIDE_WALK_RUN = "in_block", "walk_run", "outside_walk_run"
MOVE_CLASSES = (IN_BLOCK, WALK_RUN, OUTSIDE_WALK_RUN)
REENTRY = "reentry"                              # the head of plan_invariants_register._reentry's row
GATHER = "gather"                                # the register event kind the close's gather is
Key = tuple[int, int, int]                       # (voice, bar, w): one scripted window
Seat = tuple[int, int]                           # (voice, bar)


@dataclasses.dataclass(frozen=True)
class Block:
    """A maximal run of T bars resting one voice: one unaccompanied passage."""
    start: int
    end: int
    voice: int


@dataclasses.dataclass(frozen=True)
class Solved:
    """One solve of one chain: its spans, its script, the validator's report and the presence rule's faults."""
    spans: tuple[DPSpan, ...]
    script: RegisterScript
    violations: tuple[str, ...]
    faults: tuple[PresenceFault, ...]


@dataclasses.dataclass(frozen=True)
class Solves:
    """One plan's three solves (`SOLVES`) over HEAD's own chain, and the T bars they differ at."""
    read: PlanRead
    tacet: Mapping[int, int]
    blocks: tuple[Block, ...]
    events: tuple[RegisterEvent, ...]
    by_name: Mapping[str, Solved]


# -- the T bars ------------------------------------------------------------------------------------------------------

def tacet_voices(*, spec: FigurationSpec) -> tuple[int, ...]:
    """The voices *spec*'s planned texture seats T, ascending -- the texture's own `tacet_parts`, never restated."""
    assert spec.texture is not None, (
        f"S1.4 reporter: the span at bar {spec.start_bar} carries no planned texture -- every span of a spun-path "
        f"Form is stamped by planner.texture_plan (L021)")
    return tuple(sorted(spec.texture.tacet_parts))


def tacet_bars(*, plan: FormalPlan) -> dict[int, int]:
    """bar -> T voice over every span whose texture seats one, asserted to be the bars of the owner schedule's `solo`
    turns (the texture planner marks a span T off the solo turn it starts in, S1.0 C21)."""
    out: dict[int, int] = {}
    for spec in plan.figurations:
        voices = tacet_voices(spec=spec)
        assert len(voices) <= 1, (
            f"S1.4 reporter: the span at bar {spec.start_bar} seats voices {list(voices)} T -- an N=2 solo rests its "
            f"one principal; a wider solo needs this reporter's rows per T voice")
        out.update({bar: voice for voice in voices for bar in range(spec.start_bar, spec.start_bar + spec.bars)})
    turns = () if plan.owner_schedule is None else plan.owner_schedule.turns
    solo = {bar for turn in turns if turn.cause == OWNER_CAUSE_SOLO for bar in range(turn.start, turn.start + turn.bars)}
    assert set(out) == solo, (
        f"S1.4 reporter: the textures seat a voice T at bars {sorted(out)}, the owner schedule's solo turns own bars "
        f"{sorted(solo)} -- the two are one statement (S1.0 C21)")
    return out


def blocks_of(*, tacet: Mapping[int, int]) -> tuple[Block, ...]:
    """The T bars as maximal runs of consecutive bars resting one voice, ascending."""
    out: list[Block] = []
    for bar in sorted(tacet):
        if out and (out[-1].end, out[-1].voice) == (bar - 1, tacet[bar]):
            out[-1] = dataclasses.replace(out[-1], end=bar)
            continue
        out.append(Block(start=bar, end=bar, voice=tacet[bar]))
    return tuple(out)


# -- the chains ------------------------------------------------------------------------------------------------------

def _t_bar(*, span: DPSpan, tacet: Mapping[int, int]) -> int | None:
    """The T bar *span* is the walk of; None when it covers no T bar. Any other span on a T bar is refused."""
    hit = [bar for bar in span.bars if bar in tacet]
    if not hit:
        return None
    assert span.bars == (hit[0],) and span.voices == (tacet[hit[0]],), (
        f"S1.4 reporter: the chain shape moved -- HEAD's span over bars {span.bars} seats {span.voices} on the T bar "
        f"{hit[0]}, not the one-bar walk of its T voice v{tacet[hit[0]]} (register_script_costs_spans.figuration_bars)")
    return hit[0]


def _t_bars(*, head: Sequence[DPSpan], tacet: Mapping[int, int]) -> list[int | None]:
    """Per HEAD span its T bar (`_t_bar`); every T bar must be the walk of exactly one span."""
    got = [_t_bar(span=span, tacet=tacet) for span in head]
    walked = sorted(bar for bar in got if bar is not None)
    assert walked == sorted(tacet), (
        f"S1.4 reporter: the chain shape moved -- HEAD's walk spans cover the T bars {walked}, not {sorted(tacet)} "
        f"once each")
    return got


def s14_chain(*, head: tuple[DPSpan, ...], figurations: Sequence[FigurationSpec],
              tacet: Mapping[int, int]) -> tuple[DPSpan, ...]:
    """S1.4: HEAD's chain with each T bar's walk replaced by production's tacet node for that bar (A007: the node is
    stated once); every other span is HEAD's own object."""
    nodes = {node.bars[0]: node for spec in figurations if tacet_voices(spec=spec) for node in tacet_nodes(fg=spec)}
    assert sorted(nodes) == sorted(tacet), (
        f"S1.4 reporter: the tacet nodes cover bars {sorted(nodes)}, the T bars are {sorted(tacet)}")
    return tuple(span if bar is None else nodes[bar] for span, bar in zip(head, _t_bars(head=head, tacet=tacet)))


def gapless_chain(*, head: tuple[DPSpan, ...], tacet: Mapping[int, int]) -> tuple[DPSpan, ...]:
    """DIAGNOSTIC: HEAD's chain with each T bar's walk deleted -- "no DPSpan", read literally."""
    return tuple(span for span, bar in zip(head, _t_bars(head=head, tacet=tacet)) if bar is None)


def same_chain(*, chain: Sequence[DPSpan], head: Sequence[DPSpan]) -> bool:
    """*chain* IS HEAD's: the same span objects, in order."""
    return len(chain) == len(head) and all(a is b for a, b in zip(chain, head))


def chains(*, head: tuple[DPSpan, ...], figurations: Sequence[FigurationSpec],
           tacet: Mapping[int, int]) -> dict[str, tuple[DPSpan, ...]]:
    """The three chains (`SOLVES` order); on a plan with no T seat both variants are HEAD's own spans, asserted."""
    got = {HEAD: head, S14: s14_chain(head=head, figurations=figurations, tacet=tacet),
           GAPLESS: gapless_chain(head=head, tacet=tacet)}
    assert tacet or all(same_chain(chain=chain, head=head) for chain in got.values()), (
        f"S1.4 reporter: a plan with no T seat re-built its chain (spans {[len(c) for c in got.values()]} per solve, "
        f"HEAD's objects {[same_chain(chain=c, head=head) for c in got.values()]}) -- S14 and GAPLESS differ from "
        f"HEAD only at the T bars")
    return got


def assert_not_landed() -> None:
    """S1.4 has landed when the register step asserts presence: B3 binds `assert_presence` in
    `planner.register_driver_step`, and from then HEAD's own walk spans are tacet nodes -- there is no HEAD solve left
    to measure the move from. The check is STRUCTURAL, and it runs FIRST (`solves`, and the reporter's `main` before
    it reads a census artefact), before any chain is built: since B3 landed, the chain guard (`_t_bar`) would otherwise
    refuse a solo seed under the wrong name, and once D re-stages the census its readers would."""
    assert not hasattr(step, "assert_presence"), (
        "S1.4 reporter: S1.4 has landed -- `register_driver_step` asserts presence (B3), so HEAD's walk is already "
        "tacet on every T seat and there is no HEAD solve left to measure the move from. A pre-S1.4 instrument: "
        "reproduce its artefact at the commit its provenance names (data/mined/nvoice/s1_4_solo/provenance.json)")


# -- the solves ------------------------------------------------------------------------------------------------------

def solve(*, spans: tuple[DPSpan, ...], read: PlanRead, events: tuple[RegisterEvent, ...],
          m4: ReachBounds) -> Solved:
    """One chain solved and followed as `apply_ladder`'s loop follows a rung -- the later windows, the ledger, the
    report-only validator -- then read by the presence rule. Nothing is caught: an exception here is a defect."""
    plan, scoring = read.plan, read.scoring
    assert plan is not None and scoring is not None and plan.register_frame is not None
    script = with_later_windows(
        script=assemble_script(spans=spans, chosen=solve_placements(spans=spans), events=events, scoring=scoring,
                               total_bars=plan.total_bars),
        figurations=plan.figurations, grid=plan.harmonic_grid, scoring=scoring, bar_length=plan.bar_length)
    ledger = build_seam_ledger(script=script, events=events, frame=plan.register_frame, scoring=scoring,
                               m4_bounds=dict(m4), bar_length=plan.bar_length, figurations=plan.figurations,
                               grid=plan.harmonic_grid)
    violations = validate_register_plan(ledger=ledger, script=script, frame=plan.register_frame, scoring=scoring,
                                        bar_length=plan.bar_length, report_only=True)
    return Solved(spans=spans, script=script, violations=violations,
                  faults=presence_faults(script=script, figurations=plan.figurations))


def solves(*, read: PlanRead) -> Solves:
    """A DONE plan's three solves over HEAD's own chain, HEAD's asserted to be `run_register_plan`'s and its presence
    faults exactly the T walk."""
    assert_not_landed()
    plan, scoring, brief = read.plan, read.scoring, read.brief
    assert read.stage_reached == DONE and plan is not None and scoring is not None and brief is not None and (
        plan.register_frame is not None and plan.register_script is not None), (
        f"S1.4 reporter: {read.genre} seed {read.seed} reached {read.stage_reached!r} without a register frame and "
        f"script -- the population is the S0 census's, every plan of which carries a register plan")
    chain = dict(figurations=plan.figurations, entries=plan.entries, episodes=plan.episodes, grid=plan.harmonic_grid,
                 scoring=scoring, bar_length=plan.bar_length)
    events = classify_events(total_bars=plan.total_bars, **{k: v for k, v in chain.items() if k != "scoring"})
    head = build_dp_spans(frame=plan.register_frame, pair=read.pair, metre=brief.metre, **chain)
    tacet = tacet_bars(plan=plan)
    run = functools.partial(solve, read=read, events=events,
                            m4=reach_bounds_by_voice(artefact=load_register_frame(slice_name=brief.register_slice),
                                                         scoring=read.scoring))
    by_name: dict[str, Solved] = {}
    for name, spans in chains(head=head, figurations=plan.figurations, tacet=tacet).items():
        by_name[name] = by_name[HEAD] if name != HEAD and same_chain(chain=spans, head=head) else run(spans=spans)
    got = Solves(read=read, tacet=tacet, blocks=blocks_of(tacet=tacet), events=events, by_name=by_name)
    assert_head_is_the_plan(got=got)
    assert_head_presence(faults=by_name[HEAD].faults, tacet=tacet)
    return got


def assert_head_is_the_plan(*, got: Solves) -> None:
    """HEAD's re-solve IS `run_register_plan`'s: its script is the plan's where no ladder rung fired, and its
    violations are the ones the plan's `R4 Ladder entry` line names."""
    plan, head, trace = got.read.plan, got.by_name[HEAD], got.read.trace
    assert plan is not None and plan.register_script is not None
    assert ladder.rungs(trace=trace) or (head.script.bars, head.script.later) == (
        plan.register_script.bars, plan.register_script.later), (
        f"S1.4 reporter: {got.read.genre} seed {got.read.seed}: no ladder rung fired, yet HEAD's re-solve is not the "
        f"plan's script -- this solve is not run_register_plan's")
    assert list(head.violations) == ladder.entry_list(trace=trace), (
        f"S1.4 reporter: {got.read.genre} seed {got.read.seed}: HEAD's violations {list(head.violations)} are not "
        f"the plan's ladder entry {ladder.entry_list(trace=trace)}")


def assert_head_presence(*, faults: Sequence[PresenceFault], tacet: Mapping[int, int]) -> None:
    """HEAD scripts every walk, a T seat's too, so its presence faults are EXACTLY one per (T voice, T bar): the
    rule must name the walk S1.4 voids, and nothing else."""
    want = sorted((voice, bar) for bar, voice in tacet.items())
    assert sorted((fault.voice, fault.bar) for fault in faults) == want, (
        f"S1.4 reporter: HEAD's presence faults {[fault.text() for fault in faults]} are not one per T walk "
        f"(voice, bar) {want} -- the presence rule or the texture moved")


# -- the rows --------------------------------------------------------------------------------------------------------

def walk_run(*, head: Sequence[DPSpan], block: Block, tacet: Mapping[int, int]) -> frozenset[Seat]:
    """The (voice, bar) seats of *block*'s walk run (module docstring): HEAD's spans back along the chain from the
    block's first T walk while each shares a voice with the span after it, never into an earlier block; empty when
    the span before the block walks another voice."""
    first = [i for i, span in enumerate(head) if span.bars[0] == block.start]
    assert len(first) == 1, (
        f"S1.4 reporter: HEAD's chain starts {len(first)} spans at the block's first bar {block.start}, not its one "
        f"T walk")
    seats: set[Seat] = set()
    after = head[first[0]]
    for span in reversed(head[:first[0]]):
        if any(bar in tacet for bar in span.bars) or not set(span.voices) & set(after.voices):
            break
        seats |= {(voice, bar) for voice in span.voices for bar in span.bars}
        after = span
    return frozenset(seats)


def move_class(*, moved: bool, in_block: bool, in_walk_run: bool) -> str | None:
    """Where a moved window lies -- in a block, in its walk run, or outside every walk run; None when unmoved."""
    if not moved:
        return None
    if in_block:
        return IN_BLOCK
    return WALK_RUN if in_walk_run else OUTSIDE_WALK_RUN


def _window(*, script: RegisterScript, key: Key) -> BarWindow | None:
    voice, bar, w = key
    return script.bars[voice][bar - 1] if w == 0 else script.later.get(key)


def _fields(*, window: BarWindow | None) -> tuple[int, int, int] | None:
    return None if window is None else (window.target, window.lo, window.hi)


def window_rows(*, got: Solves) -> list[dict[str, object]]:
    """One row per (voice, bar, w) HEAD or S14 scripts, in that order; [] on a plan with no T seat."""
    plan = got.read.plan
    assert plan is not None
    if not got.tacet:
        return []
    head, s14 = got.by_name[HEAD].script, got.by_name[S14].script
    covering = {bar: spec for spec in plan.figurations for bar in range(spec.start_bar, spec.start_bar + spec.bars)}
    runs = {block: walk_run(head=got.by_name[HEAD].spans, block=block, tacet=got.tacet) for block in got.blocks}
    keys = {(voice, bar, 0) for script in (head, s14) for voice, windows in script.bars.items()
            for bar, window in enumerate(windows, start=1) if window is not None} | set(head.later) | set(s14.later)
    rows: list[dict[str, object]] = []
    for voice, bar, w in sorted(keys):
        assert bar in covering, f"S1.4 reporter: the script seats v{voice} at bar {bar}, which no figuration span covers"
        block = next((block for block in got.blocks if bar <= block.end), None)
        before = _fields(window=_window(script=head, key=(voice, bar, w)))
        after = _fields(window=_window(script=s14, key=(voice, bar, w)))
        in_block = block is not None and block.start <= bar
        in_run = block is not None and (voice, bar) in runs[block]
        moved = before != after
        rows.append({"voice": voice, "bar": bar, "window": w, **{
            f"{name}_{column}": None if value is None else value[i] for name, value in (("head", before), ("s14", after))
            for i, column in enumerate(("target", "lo", "hi"))},
            "moved": moved, "in_block": in_block, "block_start": None if block is None else block.start,
            "in_walk_run": in_run, "bars_before_block": None if block is None or in_block else block.start - bar,
            "spun": covering[bar].spun_cell is not None, "reseated": moved and after is not None,
            "class": move_class(moved=moved, in_block=in_block, in_walk_run=in_run)})
    return rows


# -- the plan --------------------------------------------------------------------------------------------------------

def final_cadence(*, plan: FormalPlan) -> CadenceSpec | None:
    """The close handover's final: the final cadence (`close_append._final`); None when the plan has none."""
    return _final(cadences=list(plan.cadences)) if plan.cadences else None


def floors(*, got: Solves) -> dict[str, int | None]:
    """The close's body floor per solve (`_body_floor`: the FOUNDATION's lowest body window low, K6) beside the one
    HEAD stamped on the final -- None, or HEAD's own (the S1.3 guard: arch plans stamp None, a refused plan has
    none)."""
    plan, scoring = got.read.plan, got.read.scoring
    assert plan is not None and scoring is not None
    assert scoring.formation is not None, (
        "the close floor is the formation's foundation's (the parts core's K6, S39), but this scoring carries none")
    bass = scoring.formation.foundation()
    out: dict[str, int | None] = {name: _body_floor(script=solved.script, plan=plan, voice=bass)
                                  for name, solved in got.by_name.items()}
    final = final_cadence(plan=plan)
    stamped = None if final is None else final.body_floor
    assert stamped is None or stamped == out[HEAD], (
        f"S1.4 reporter: the plan stamped body floor {stamped} on its final, HEAD's script gives {out[HEAD]}")
    return {**out, "stamped": stamped}


def final_floor_walk(*, plan: FormalPlan) -> bool | None:
    """The final's line-source `floor_walk` flag -- only a floor-walk row's close is floored by the body
    (`refloor_final`, `floored_compasses`); None when the final is not a retrieved one."""
    final = final_cadence(plan=plan)
    return None if final is None or final.retrieved is None else row_source(row=final.retrieved.line_source).floor_walk


def tacet_to_sounding(*, figurations: Sequence[FigurationSpec]) -> list[dict[str, object]]:
    """Every span boundary where a voice the span before seats T sounds in the span directly after it -- where S1.4
    B2's re-entry event is owed: production's own statement of those voices (`register_events.tacet_reentries`,
    A007), grouped per boundary bar."""
    back = tacet_reentries(figurations=list(figurations))
    return [{"bar": bar, "voices": sorted(voice for at, voice, _material in back if at == bar)}
            for bar in sorted({at for at, _voice, _material in back})]


def _target(*, window: BarWindow | None) -> int | None:
    return None if window is None else window.target


def block_record(*, block: Block, got: Solves, boundaries: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """One block: its bars and T voice, its walk run's bars, HEAD's seats inside it and at the bar before (per
    scripted voice), and whether its T voice re-enters at the bar after."""
    head, before = got.by_name[HEAD].script, block.start - 1
    run = sorted({bar for _voice, bar in walk_run(head=got.by_name[HEAD].spans, block=block, tacet=got.tacet)})
    return {"start": block.start, "end": block.end, "voice": block.voice,
            "walk_run_start": run[0] if run else block.start, "walk_run_bars": run,
            "head_seats_inside": [_target(window=head.bars[block.voice][bar - 1])
                                  for bar in range(block.start, block.end + 1)],
            "head_before": [{"bar": before, "voice": voice, "midi": windows[before - 1].target}
                            for voice, windows in sorted(head.bars.items()) if before >= 1 and windows[before - 1] is not None],
            "reenters": any(b["bar"] == block.end + 1 and block.voice in b["voices"] for b in boundaries)}


def _count(*, rows: Sequence[Mapping[str, object]], keep: Callable[[Mapping[str, object]], object]) -> int:
    return sum(1 for row in rows if keep(row))


def plan_summary(*, got: Solves, rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """The blocks, the moves per class, per solve its violations, re-entries, ladder entry and presence faults, the
    S14/GAPLESS agreement, the gather, the re-entry boundaries, and the close's floors."""
    plan = got.read.plan
    assert plan is not None
    boundaries = tacet_to_sounding(figurations=plan.figurations)
    gather = [event_bar(onset=e.onset, bar_length=plan.bar_length) for e in got.events if e.kind == GATHER]
    assert len(gather) <= 1, f"S1.4 reporter: the plan classifies {len(gather)} gather events, not at most one"
    floor, s14, gapless = floors(got=got), got.by_name[S14], got.by_name[GAPLESS]
    regime = ladder.regime(read=got.read)
    t_windows = [row for row in rows if row["in_block"] and row["head_target"] is not None]
    return {"regime": regime, "head_rungs": ladder.rungs(trace=got.read.trace),
            "blocks": [block_record(block=block, got=got, boundaries=boundaries) for block in got.blocks],
            "t_windows": len(t_windows), "t_windows_w0": _count(rows=t_windows, keep=lambda row: row["window"] == 0),
            "t_spun_windows": _count(rows=t_windows, keep=lambda row: row["spun"]),
            "moved": {cls: _count(rows=rows, keep=lambda row, cls=cls: row["class"] == cls) for cls in MOVE_CLASSES},
            "reseated": _count(rows=rows, keep=lambda row: row["reseated"]),
            "violations": {name: list(solved.violations) for name, solved in got.by_name.items()},
            "reentry": {name: [v for v in solved.violations if v.startswith(REENTRY)]
                        for name, solved in got.by_name.items()},
            # run_register_plan enters the ladder on any violation in the script regime (its `scripted` branch)
            "ladder_entry": {name: regime == ladder.REGIME_SCRIPT and bool(solved.violations)
                             for name, solved in got.by_name.items()},
            "presence_faults": {name: [fault.text() for fault in solved.faults] for name, solved in got.by_name.items()},
            "gapless_equal": (s14.script.bars, s14.script.later, s14.violations) == (
                gapless.script.bars, gapless.script.later, gapless.violations),
            "gather_bar": gather[0] if gather else None,
            "gather_in_block": gather[0] in got.tacet if gather else None,
            "tacet_to_sounding": boundaries, "body_floor": floor, "floor_changed": floor[S14] != floor[HEAD],
            "floor_delta": None if floor[S14] is None or floor[HEAD] is None else floor[S14] - floor[HEAD],
            "final_floor_walk": final_floor_walk(plan=plan)}


def measure_plan(*, read: PlanRead, approved: bool) -> tuple[dict[str, object], list[dict[str, object]]]:
    """One plan's summary and its scripted windows' rows; a plan HEAD refused has its refusal, no solve and no rows."""
    head = {"genre": read.genre, "seed": read.seed, "key": None if read.brief is None else read.brief.home_key,
            "p4_approved": approved, "stage_reached": read.stage_reached,
            "head_refusal": None if read.refusal is None else dataclasses.asdict(read.refusal)}
    if read.stage_reached != DONE:
        return head, []
    got = solves(read=read)
    rows = [{"genre": read.genre, "seed": read.seed, "p4_approved": approved, **row} for row in window_rows(got=got)]
    return {**head, **plan_summary(got=got, rows=rows)}, rows
