"""nvoice_s1_1a_plan -- S1.1a's dark reporter, the PLAN layer: prelude_arch's legacy plan beside the same plan
built on the register plan (the `register_slice` overlaid), per bar (prelude_voices.md sec 10 S1.1a).

Both plans are HEAD's own chain (`nvoice_plan_read.plan_read`, the overlay merged into the brief). They must be ONE
plan save the register plan -- the overlay plan's specs with their lanes stripped, and its harmonic grid, ARE the
legacy plan's (`assert_one_plan`), or a per-bar comparison would read two different pieces.

PER SEED (`seed_plan`), read DARK off the overlay plan's own trace: census item (ii)'s own row
(`plan_census_ladder.measure` -- the regime, the gate, the entry count, the rungs with their residuals), the
refusal's raising line, the rung that cleared the ladder, and every violation the ladder was entered with
(`plan_census_ladder.entry_list`), parsed to (kind, voice, bar) and labelled with its bar's phase (`entry_row`).

PER BAR (`bar_rows`: every HEAD/SPIN/GATHER/PEDAL bar, labelled by `plan_census_arch.plan_phases`):
  degree           the bar chord's root degree in the span's key (one chord window per bar, asserted);
  nearest_home_dp  the DP's own candidate nearest the DP's own home seat (`build_dp_spans`; a tie goes low);
  dp_seat_raw      the walk's seat as the DP solves it BEFORE the ladder (`solve_register_script`);
  dp_seat          the walk's seat in the plan's script, after the ladder (`plan.register_script`).
A SPUN bar (HEAD, SPIN) adds the render's seats (`seat_columns`):
  legacy_target    `support_target` on the LEGACY spec (no lane): 52 soprano-led, 76 bass-led;
  legacy_seat      `pair_seats_at` aimed at it, in MIDI -- the seat HEAD renders today;
  lane_lo/hi       the stamped lane's bounds (its target is `dp_seat`, asserted);
  new_seat         `pair_seats` on the overlay spec: the seat the render reads off the lane;
  seat_moved, move_class (`move_class`), census_vi_moves (`plan_census_arch.bass_seat_row`, bass-led SPIN only).
A PEDAL-family bar (GATHER, PEDAL) is `rendered: false`: the DP seats its walk, but no lane is stamped and no render
reads it, so its seat columns are null. Nothing here restates an engine rule: every seat is the engine's function.
The MOVE CLASS of a moved seat is read down the chain from the render to the DP's home, the first that applies:
`clearance` (the render's clearance moved it off the lane target), `ladder` (a rung moved the DP seat), `continuity`
(the DP seated another octave than the one nearest its home), `octave_to_home` (census (vi)'s move: onto that seat).

PRIVATE CROSS-MODULE READS, of sibling tools: `plan_census_arch._nearest` (census (vi)'s tie rule) and `_slot`
(its one-window-per-bar read), so this layer and census (vi) cannot disagree on either.

PRE-S1.1a: `legacy_target` reads `support_target`'s plan-less branch, which S1.1a deleted (a lane-less spec is now
refused there); `preconditions` refuses first on any checkout where S1.1a has landed (nvoice_s1_1a_reporter).
"""
from __future__ import annotations

import dataclasses
import re
from typing import Mapping

import plan_census_arch as arch
import plan_census_ladder as ladder
from common.domain import FigurationSpec, FormalPlan, ResolvedBrief, Scoring
from common.domain_register import RegisterScript
from common.domain_span_texture import SpanTexture
from nvoice_plan_read import DONE, PlanRead
from planner.register_events import classify_events
from planner.register_script_costs import DPSpan, build_dp_spans
from planner.register_script_solve import solve_register_script
from planner.texture_preset_load import texture_seat_targets
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi, root_degree_in_frame
from register.span_frame import texture_of
from register.support_seat import pair_seats, pair_seats_at, support_target

FINAL = "final"   # the phase of a bar past the body: the terminal cadence's
CLEARANCE, LADDER, CONTINUITY, OCTAVE_TO_HOME = "clearance", "ladder", "continuity", "octave_to_home"
MOVE_CLASSES = (CLEARANCE, LADDER, CONTINUITY, OCTAVE_TO_HOME)
SEAT_COLUMNS = ("legacy_target", "legacy_seat", "lane_lo", "lane_hi", "new_seat", "seat_moved", "move_class",
                "census_vi_moves")
_VIOLATION = re.compile(r"(\w+) v(\d+)(?:/\d+)? bar (\d+): .+")   # plan_invariants_register's violation head


@dataclasses.dataclass(frozen=True)
class _Solved:
    """One overlay plan's DP, read per bar: its spans, its pre-ladder script and the plan's own script, and its brief
    (whose texture preset names the seat targets census (vi) reads its walk home off, K4)."""
    plan: FormalPlan
    scoring: Scoring
    spans: Mapping[int, DPSpan]
    raw: RegisterScript
    script: RegisterScript
    brief: ResolvedBrief


def preconditions(*, legacy: PlanRead, overlay: PlanRead, slice_name: str) -> None:
    """The legacy plan built and declares no slice; the overlay plan's brief carries the one asked for."""
    assert legacy.stage_reached == DONE and legacy.brief is not None and overlay.brief is not None, (
        f"S1.1a reporter: {legacy.genre} seed {legacy.seed}: the legacy plan reached {legacy.stage_reached!r} and "
        f"the overlay brief {'resolved' if overlay.brief else 'did not resolve'} -- HEAD composes every legacy seed")
    assert not legacy.brief.register_slice, (
        f"S1.1a reporter: {legacy.genre} already declares register_slice {legacy.brief.register_slice!r}: S1.1a has "
        f"landed, so there is no legacy plan left to measure the move from")
    assert overlay.brief.register_slice == slice_name, (
        f"S1.1a reporter: the overlay asked for register_slice {slice_name!r} and the brief resolved "
        f"{overlay.brief.register_slice!r} -- the overlay never reached the brief")


def _unlaned(spec: FigurationSpec) -> FigurationSpec:
    gv = spec.gait_variant
    return spec if gv is None else dataclasses.replace(spec, gait_variant=dataclasses.replace(gv, lanes=None))


def assert_one_plan(*, legacy: FormalPlan, overlay: FormalPlan) -> None:
    """The overlay plan is the legacy plan plus its register plan: same specs (lanes aside), same grid."""
    assert [_unlaned(fg) for fg in overlay.figurations] == list(legacy.figurations) and (
        overlay.harmonic_grid == legacy.harmonic_grid), (
        "S1.1a reporter: the overlay plan's spans or harmonic grid differ from the legacy plan's beyond the lanes -- "
        "the register slice moved the plan itself, so a per-bar seat comparison would read two pieces")


def phase_map(*, read: PlanRead, plan: FormalPlan) -> dict[int, str]:
    """Every bar's phase in *plan*, laid out as *read*'s piece is (its brief and scored formation): its span's
    label, or FINAL past the body."""
    labelled = {bar: label for label, spec in arch.plan_phases(brief=read.brief, scoring=read.scoring, plan=plan)
                for bar in range(spec.start_bar, spec.start_bar + spec.bars)}
    return {bar: labelled.get(bar, FINAL) for bar in range(1, plan.total_bars + 1)}


def entry_row(text: str, phase_of: Mapping[int, str]) -> dict[str, object]:
    """One violation the ladder was entered with, as (kind, voice, bar, phase)."""
    match = _VIOLATION.fullmatch(text)
    assert match is not None, (
        f"S1.1a reporter: the entry violation {text!r} does not read as {_VIOLATION.pattern!r} -- "
        f"plan_invariants_register's format moved: update this parser")
    bar = int(match[3])
    return {"kind": match[1], "voice": int(match[2]), "bar": bar, "phase": phase_of[bar]}


def seed_plan(read: PlanRead, phase_of: Mapping[int, str]) -> dict[str, object]:
    """The overlay plan's gate and ladder, measured dark: census item (ii)'s own row (`plan_census_ladder.measure`,
    its cross-checks included), plus the entry violations by phase and the rung that cleared them."""
    (row,) = ladder.measure(read)
    entries = [entry_row(text, phase_of) for text in ladder.entry_list(read.trace)]
    fired = list(row["rungs"])
    return {"stage_reached": row["stage_reached"], "regime": row["regime"], "gate": row["gate"],
            "raised_at": None if read.refusal is None else read.refusal.raised_at,
            "message_first_line": None if read.refusal is None else read.refusal.message_first_line,
            "entry_violations": row["entry_violations"], "entries": entries,
            "entry_phases": sorted({str(entry["phase"]) for entry in entries}), "rungs": fired,
            "cleared_at_rung": fired[-1]["rung"] if fired and fired[-1]["residual"] == 0 else None}


def move_class(*, legacy_seat: int, nearest_home: int, dp_raw: int, dp_seat: int, new_seat: int) -> str | None:
    """Why a seat moved, read down the chain from the render to the DP's home; None when it did not."""
    if legacy_seat == new_seat:
        return None
    if new_seat != dp_seat:
        return CLEARANCE
    if dp_seat != dp_raw:
        return LADDER
    return CONTINUITY if dp_raw != nearest_home else OCTAVE_TO_HOME


def solved(overlay: PlanRead) -> _Solved:
    """The overlay plan's DP inputs and its pre-ladder solve, as `run_register_plan` builds them."""
    plan, scoring, brief = overlay.plan, overlay.scoring, overlay.brief
    assert plan is not None and scoring is not None and brief is not None and plan.register_frame is not None and (
        plan.register_script is not None), "S1.1a reporter: a DONE overlay plan carries its brief, frame and script"
    chain = dict(figurations=plan.figurations, entries=plan.entries, episodes=plan.episodes, grid=plan.harmonic_grid,
                 scoring=scoring, bar_length=plan.bar_length)
    spans = build_dp_spans(frame=plan.register_frame, **chain)
    by_bar = {span.bars[0]: span for span in spans}
    assert all(len(span.bars) == 1 for span in spans) and len(by_bar) == len(spans), (
        "S1.1a reporter: a figuration chain's DP spans are one per bar (register_script_costs._figuration_bars)")
    raw = solve_register_script(frame=plan.register_frame, events=classify_events(
        total_bars=plan.total_bars, **{k: v for k, v in chain.items() if k != "scoring"}),
                                total_bars=plan.total_bars, **chain)
    return _Solved(plan=plan, scoring=scoring, spans=by_bar, raw=raw, script=plan.register_script, brief=brief)


def _target(script: RegisterScript, *, voice: int, bar: int, plan: FormalPlan) -> int | None:
    window = script.window(voice=voice, bar=bar, bar_length=plan.bar_length, onset=(bar - 1) * plan.bar_length)
    return None if window is None else window.target


def seat_columns(dp: _Solved, *, label: str, legacy: FigurationSpec, spec: FigurationSpec, bar: int,
                 texture: SpanTexture, dp_row: Mapping[str, object]) -> dict[str, object]:
    """A spun bar's render seats: the legacy aim's, and the lane's; the walk is the span's planned principal."""
    slot = arch._slot(plan=dp.plan, bar=bar)
    lanes = spec.gait_variant.lanes if spec.gait_variant is not None else None
    lane = None if lanes is None else lanes.get(texture.principal, {}).get((bar, 0))
    assert lane is not None and lane.target == dp_row["dp_seat"], (
        f"S1.1a reporter: spun bar {bar}'s walk v{texture.principal} has lane {lane} against the script seat "
        f"{dp_row['dp_seat']} -- register_lanes stamps every spun bar's w=0 lane off the script")
    up, down = cell_reach(spec.spun_cell.intervals)
    seat = dict(slot=slot, spec=spec, bar=bar, frame_key=spec.from_key, up=up, down=down,
                fig_inst=dp.scoring.assignments[texture.runner], sup_inst=dp.scoring.assignments[texture.principal])
    midi = key_pos_midi(spec.from_key)
    aim = support_target(spec=legacy, bar=bar, w=0)
    old, new = midi(pair_seats_at(**seat, sup_target=aim)[1]), midi(pair_seats(**seat, w=0)[1])
    census = (arch.bass_seat_row(spec=spec, bar=bar, slot=slot, scoring=dp.scoring,
                                 seats=texture_seat_targets(texture=dp.brief.texture, scoring=dp.scoring))["moves"]
              if label == arch.SPIN and not texture.runner_above else None)
    return {"legacy_target": aim, "legacy_seat": old, "lane_lo": lane.lo, "lane_hi": lane.hi, "new_seat": new,
            "seat_moved": old != new, "census_vi_moves": census,
            "move_class": move_class(legacy_seat=old, nearest_home=int(dp_row["nearest_home_dp"]),
                                     dp_raw=int(dp_row["dp_seat_raw"]), dp_seat=int(dp_row["dp_seat"]), new_seat=new)}


def bar_row(dp: _Solved, *, label: str, legacy: FigurationSpec, spec: FigurationSpec, bar: int) -> dict[str, object]:
    """One body bar: the DP's view of its walk (the span's planned principal), and on a spun bar the render's
    seats."""
    texture = texture_of(spec=spec)
    walk, span = texture.principal, dp.spans[bar]
    row: dict[str, object] = {
        "bar": bar, "phase": label, "lead_role": dp.scoring.formation.label_of(spec.lead_part), "walk_voice": walk,
        "fig_voice": texture.runner,
        "degree": root_degree_in_frame(slot=arch._slot(plan=dp.plan, bar=bar), frame_key=spec.from_key),
        "rendered": spec.spun_cell is not None,
        "nearest_home_dp": arch._nearest(span.candidates[walk], span.home_seat[walk]),
        "dp_seat_raw": _target(dp.raw, voice=walk, bar=bar, plan=dp.plan),
        "dp_seat": _target(dp.script, voice=walk, bar=bar, plan=dp.plan)}
    if spec.spun_cell is None:
        return {**row, **dict.fromkeys(SEAT_COLUMNS)}
    return {**row, **seat_columns(dp, label=label, legacy=legacy, spec=spec, bar=bar, texture=texture, dp_row=row)}


def bar_rows(*, legacy: PlanRead, overlay: PlanRead) -> list[dict[str, object]]:
    """Every body bar of a DONE overlay plan, in bar order; the legacy plan's spec beside each."""
    assert legacy.plan is not None and legacy.brief is not None and overlay.stage_reached == DONE
    dp = solved(overlay)
    assert_one_plan(legacy=legacy.plan, overlay=dp.plan)
    assert ladder.rungs(overlay.trace) or dp.raw.bars == dp.script.bars, (
        "S1.1a reporter: no ladder rung fired, yet the re-solved script differs from the plan's -- the pre-ladder "
        "solve here is not run_register_plan's")
    old = {(fg.start_bar, fg.bars, fg.lead_part): fg for fg in legacy.plan.figurations}
    return [bar_row(dp, label=label, legacy=old[(spec.start_bar, spec.bars, spec.lead_part)], spec=spec, bar=bar)
            for label, spec in arch.plan_phases(brief=legacy.brief, scoring=legacy.scoring, plan=dp.plan)
            for bar in range(spec.start_bar, spec.start_bar + spec.bars)]
