"""The driver's DARK register plan step (register_authority_specs.md S4, S4.8 wiring).

One call the driver makes right after the plan is built, before any note is rendered: draw the
frame, classify the events, solve the script, build + validate (report-only) the ledger, run the
ladder if it reports anything, and trace the planned table. No renderer reads the result -- S1
is byte-inert (E008); the ONLY production readers are this dark path and the tracer. Runs for
the genres that have a register hull artefact (prelude -> preludes, invention -> inventions);
canon takes the degenerate exempt path (S4.7); every other genre returns None (its register
authority joins at a later stage). This module is the single production caller that satisfies
the S4.8 wiring gate for draw_frame/classify_events/solve_register_script/build_seam_ledger/
validate_register_plan/apply_ladder (and, through the tracer, RegisterScript.window).
"""
from dataclasses import dataclass

from canon.canon_band import dux_band
from common.domain import Scoring
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterFrame,
                                    RegisterScript)
from planner.plan_invariants_register import validate_register_plan
from planner.register_events import classify_events
from planner.register_frame_draw import draw_frame
from planner.register_frame_load import load_register_frame
from planner.register_ladder import apply_ladder
from planner.register_ledger_build import build_seam_ledger, reach_bounds
from planner.register_script_solve import solve_register_script
from planner.register_trace import trace_register_plan

_REGISTER_SLICE: dict[str, str] = {"prelude": "preludes", "invention": "inventions"}


@dataclass(frozen=True)
class RegisterPlanResult:
    frame: RegisterFrame
    script: RegisterScript


def run_register_plan(*, plan, scoring: Scoring, brief, tracer) -> RegisterPlanResult | None:
    """Draw + solve + validate the register plan, dark; None where no artefact covers the genre."""
    if plan.genre == "canon":
        return _canon_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer)
    slice_dir = _REGISTER_SLICE.get(plan.genre)
    if slice_dir is None:
        return None
    frame = draw_frame(scoring=scoring, slice_name=slice_dir, total_bars=plan.total_bars,
                       seed=brief.seed)
    events = classify_events(figurations=plan.figurations, entries=plan.entries,
                             episodes=plan.episodes, grid=plan.harmonic_grid, scoring=scoring,
                             total_bars=plan.total_bars, bar_length=plan.bar_length)
    script = solve_register_script(frame=frame, events=events, figurations=plan.figurations,
                                   entries=plan.entries, episodes=plan.episodes,
                                   grid=plan.harmonic_grid, scoring=scoring,
                                   total_bars=plan.total_bars, bar_length=plan.bar_length)
    m4 = reach_bounds(artefact=load_register_frame(slice_name=slice_dir), scoring=scoring)
    ledger = build_seam_ledger(script=script, events=events, frame=frame, scoring=scoring,
                               m4_bounds=m4, bar_length=plan.bar_length)
    violations = validate_register_plan(ledger=ledger, script=script, frame=frame,
                                        scoring=scoring, bar_length=plan.bar_length,
                                        report_only=True)
    if violations:
        script = apply_ladder(frame=frame, events=events, figurations=plan.figurations,
                              entries=plan.entries, episodes=plan.episodes,
                              grid=plan.harmonic_grid, scoring=scoring,
                              total_bars=plan.total_bars, bar_length=plan.bar_length,
                              m4_bounds=m4, violations=violations, tracer=tracer)
    trace_register_plan(script=script, frame=frame, bar_length=plan.bar_length,
                        violations=violations, regime="script", tracer=tracer)
    return RegisterPlanResult(frame=frame, script=script)


def _canon_plan(*, plan, scoring: Scoring, brief, tracer) -> RegisterPlanResult | None:
    """Canon is by-construction register: one tonic-anchored band, no events, OK-by-exemption
    (S4.7). The band IS the proof object; the ledger emits zero rows."""
    if brief.canon is None:
        return None
    lo, hi = dux_band(scoring=scoring, lock=brief.canon, home_key=brief.home_key)
    centre, half = (lo + hi) / 2, (hi - lo) // 2
    voices = tuple(sorted(scoring.assignments))
    frame = RegisterFrame(
        home={v: HomeBand(centre=centre, half_width=half) for v in voices},
        shape={v: "flat" for v in voices}, opening={v: 0 for v in voices},
        apex=ApexSpan(bar_lo=1, bar_hi=plan.total_bars, midi_by_voice={v: hi for v in voices}),
        gather=GatherSpec(bars_from_end=0, target_by_voice={v: round(centre) for v in voices}),
        home_shift=None)
    window = BarWindow(target=round(centre), lo=lo, hi=hi)
    script = RegisterScript(bars={v: (window,) * plan.total_bars for v in voices}, events=())
    validate_register_plan(ledger=(), script=script, frame=frame, scoring=scoring,
                           bar_length=plan.bar_length, report_only=True)
    trace_register_plan(script=script, frame=frame, bar_length=plan.bar_length, violations=(),
                        regime="script", tracer=tracer)
    return RegisterPlanResult(frame=frame, script=script)
