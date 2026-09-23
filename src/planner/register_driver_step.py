"""The driver's DARK register plan step (register_authority_specs.md S4, S4.8 wiring).

One call the driver makes right after the plan is built, before any note is rendered: read the
plan's frame (drawn by `formal_planner.plan` before the spans, S1.0 C8), classify the events, solve
the script, build + validate (report-only) the ledger, run the ladder if it reports anything, and
trace the planned table. No renderer reads the result -- S1
is byte-inert (E008); the ONLY production readers are this dark path and the tracer. Membership
is DATA, never a genre name in code (M010, finding #0339): a genre that declares
`register_slice:` in its YAML draws the hull of that slice; the canon takes the degenerate exempt
path off its `canon:` lock (S4.7); every other genre returns None (its register authority joins
at a later stage). This module is the single production caller that satisfies
the S4.8 wiring gate for classify_events/solve_register_script/build_seam_ledger/
validate_register_plan/apply_ladder (and, through the tracer, RegisterScript.window); draw_frame's is
`formal_planner.plan`.
"""
from dataclasses import dataclass, replace
from fractions import Fraction

from canon.canon_band import dux_band
from common.constants import FULL_MIDI_RANGE
from common.domain import FigurationSpec, GeneratedSubjectPair, Scoring
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterFrame,
                                    RegisterScript)
from common.voice_layout import from_scoring
from planner.cadence_final_draw import FinalCadenceRequest, refloor_final
from planner.plan_invariants_register import validate_register_plan
from register.span_frame import span_roles
from planner.register_events import classify_events
from planner.register_frame_load import load_register_frame
from planner.register_ladder import apply_ladder
from planner.register_ledger_build import build_seam_ledger, reach_bounds
from planner.register_script_solve import solve_register_script
from planner.register_trace import trace_register_plan


@dataclass(frozen=True)
class RegisterPlanResult:
    script: RegisterScript          # the frame is the plan's own (`FormalPlan.register_frame`, S1.0 C8)


def run_register_plan(*, plan, scoring: Scoring, brief, tracer,
                      pair: GeneratedSubjectPair | None = None) -> RegisterPlanResult | None:
    """Draw + solve + validate the register plan, dark; None where no artefact covers the genre.

    `pair` is the imitative chain's material: its entries claim their own lines' reach
    (`entry_material_reach`), so the plan must be handed the pair that sounds them."""
    if brief.canon is not None:
        return _canon_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer)
    slice_dir = brief.register_slice
    if not slice_dir:
        return None
    frame: RegisterFrame | None = plan.register_frame
    assert frame is not None, (
        f"{brief.genre} declares register_slice {slice_dir!r} but its plan carries no register frame: "
        f"formal_planner.plan draws it before the spans (S1.0 C8) -- a plan built without it cannot be scripted")
    events = classify_events(figurations=plan.figurations, entries=plan.entries,
                             episodes=plan.episodes, grid=plan.harmonic_grid, scoring=scoring,
                             total_bars=plan.total_bars, bar_length=plan.bar_length)
    script = solve_register_script(frame=frame, events=events, figurations=plan.figurations,
                                   entries=plan.entries, episodes=plan.episodes,
                                   grid=plan.harmonic_grid, scoring=scoring,
                                   total_bars=plan.total_bars, bar_length=plan.bar_length,
                                   pair=pair)
    artefact = load_register_frame(slice_name=slice_dir)
    m4 = reach_bounds(artefact=artefact)
    ledger = build_seam_ledger(script=script, events=events, frame=frame, scoring=scoring,
                               m4_bounds=m4, bar_length=plan.bar_length)
    violations = validate_register_plan(ledger=ledger, script=script, frame=frame,
                                        scoring=scoring, bar_length=plan.bar_length,
                                        report_only=True)
    # The LADDER belongs to the gating regime (Q1, below). Its rungs change the DP's input and
    # its terminal rung REFUSES the seed (L030), which is a proportionate answer for a plan a
    # renderer reads and an indefensible one for a plan nothing reads: the imitative chain is
    # dark, and a piece may not be thrown away because a diagnostic could not be proved. The
    # ladder's own docstring still reads the other way (rung 5 refuses "on a committed-subject
    # path"); that predates Q1 and Q1 governs. Measured on the imitative chain once its windows
    # became the material's real extent: one 1-semitone apex breach on invention C/1000 came back
    # from rung 1 -- which drops the top candidate from EVERY span, harmless while a span had one
    # candidate -- with nine seam-reach violations, and rung 5 refused the seed. Six of twelve
    # swept seeds refused the same way, every one of them composing cleanly.
    scripted: bool = bool(plan.figurations)
    if violations:
        # What the ladder is being asked to clear, named before the first rung fires: the rung
        # log below reports only what SURVIVES each rung, so without this the entry condition is
        # invisible and a rung that makes things worse reads as the cause.
        tracer.trace_register([f"R4 Ladder entry: {len(violations)} violations "
                               f"-- {'; '.join(violations)}"])
    if violations and scripted:
        script = apply_ladder(frame=frame, events=events, figurations=plan.figurations,
                              entries=plan.entries, episodes=plan.episodes,
                              grid=plan.harmonic_grid, scoring=scoring,
                              total_bars=plan.total_bars, bar_length=plan.bar_length,
                              m4_bounds=m4, violations=violations, pair=pair, tracer=tracer)
        # Gate against the event chain the ladder RETURNED (script.events), not the pre-ladder
        # `events`: rungs 2/3 mutate the chain (insert breath entries, drop exchanges), so the
        # returned script carries a different chain and the pre-ladder ledger would re-judge a
        # seam the ladder excused -- one event chain, end to end (#0337).
        ledger = build_seam_ledger(script=script, events=script.events, frame=frame, scoring=scoring,
                                   m4_bounds=m4, bar_length=plan.bar_length)
    # Q1 (operator ruling 2026-08-27): the figuration/prelude path is the SCRIPT regime and GATES --
    # a walk seam it cannot prove after the ladder refuses at plan time (L030); the imitative path
    # is the legacy DARK regime (no renderer reads it) and stays report-only until its own stage.
    # The regime tag on the trace (S4.6: `script` | `legacy`) tracks the SAME distinction as the
    # gate's report_only and as the ladder's reach above, never hardwired -- a dark imitative plan
    # traces `[legacy]`, not `[script]`.
    gated = validate_register_plan(ledger=ledger, script=script, frame=frame, scoring=scoring,
                                   bar_length=plan.bar_length, report_only=not scripted)
    trace_register_plan(script=script, frame=frame, bar_length=plan.bar_length,
                        violations=gated, regime="script" if scripted else "legacy",
                        floor_exception=artefact.floor_exception, tracer=tracer)
    return RegisterPlanResult(script=script)


def _walk_targets(*, script: RegisterScript, figurations: list[FigurationSpec], scoring: Scoring,
                  total_bars: int, bar_length: Fraction
                  ) -> tuple[tuple[int, ...], tuple[tuple[int, int], ...]]:
    """The walk/support voice's per-bar SEAT target AND sounding window (lo, hi), absolute-bar
    1-based, off the solved script -- the values the spun seat/second voice read from `walk_targets`
    / `walk_window` (S13.7). Only SPUN spans; pedal/cadence bars keep (0, FULL_MIDI_RANGE), never
    read by the spun seat."""
    layout = from_scoring(scoring=scoring)
    targets: list[int] = [0] * total_bars
    windows: list[tuple[int, int]] = [FULL_MIDI_RANGE] * total_bars
    for fg in figurations:
        if fg.spun_cell is None:
            continue
        walk = span_roles(spec=fg, layout=layout).walk_voice
        for bar in range(fg.start_bar, fg.start_bar + fg.bars):
            if 1 <= bar <= total_bars:
                w = script.window(voice=walk, bar=bar, bar_length=bar_length,
                                  onset=(bar - 1) * bar_length)
                if w is not None:
                    targets[bar - 1], windows[bar - 1] = w.target, (w.lo, w.hi)
    return tuple(targets), tuple(windows)


def attach_register_plan(*, plan, scoring: Scoring, brief, tracer,
                         final_request: FinalCadenceRequest | None,
                         pair: GeneratedSubjectPair | None = None):
    """Run the register plan, then stamp the WALK voice's per-bar target + window onto the
    figuration specs' `walk_targets` / `walk_window` (S13.7) so the spun seat and second voice read
    them -- the figure keeps its trajectory, only the walk/support voice is scripted at S2. Returns
    `plan` unchanged where no artefact covers the genre, the genre carries no figuration spans, or
    the genre is the canon degenerate frame (S4.7: register-by-construction, no walk to stamp).
    Otherwise the solved script also rides on `plan.register_script`, for the post-render
    realized-register trace (S13.5, diagnostics only). `final_request` is the model's own statement
    of its final (`final_cadence_request`), from which the close handover re-walks a retrieved final
    the body's floor rules out (#0417); None for a Form that appends no close."""
    result = run_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer, pair=pair)
    # The canon degenerate frame (S4.7) is a NON-None result -- run_register_plan has already drawn
    # and traced its by-construction one-band proof object -- but its figuration specs are the
    # ground re-barred, not spun figures (no gait_variant, so no walk voice to script). It has no
    # walk to stamp, so it must not enter walk-stamping: return the plan unchanged, exactly as the
    # imitative dark path (result is None) does. `brief.canon` is the same degenerate-path signal
    # run_register_plan itself branches on (#0340).
    if result is None or brief.canon is not None:
        return plan
    # The close handover is stamped FIRST and independently of the walk: seating the final is a
    # property of having a frame, not of having figuration spans. Gating it on `plan.figurations`
    # made it prelude-only, so the invention -- the one imitative genre with a register artefact
    # (`register_slice`; sinfonia and duetto declare none and never reach this line) -- kept the
    # finding-0316 compass-floor seat and closed just above its floor instead of near the body --
    # measured on invention C/1000: the close sat on C4/G1 against a frame whose own gather targets
    # are 70/47, ten semitones below the body it had just left.
    plan = _stamp_close_handover(plan=replace(plan, register_script=result.script),
                                 frame=plan.register_frame, script=result.script, scoring=scoring,
                                 request=final_request, tracer=tracer)
    if not plan.figurations:
        return plan
    targets, windows = _walk_targets(script=result.script, figurations=plan.figurations,
                                     scoring=scoring, total_bars=plan.total_bars,
                                     bar_length=plan.bar_length)
    figs = [replace(fg, gait_variant=_stamp_walk(gv=fg.gait_variant, targets=targets,
                                                 windows=windows))
            for fg in plan.figurations]
    return replace(plan, figurations=figs)


def _stamp_walk(*, gv, targets: tuple[int, ...], windows: tuple[tuple[int, int], ...]):
    """Add `walk_targets` + `walk_window` to a figuration spec's GaitVariant, preserving the figure
    trajectory's `register_targets`. A DEDICATED pair, not the gait `bass_targets` (Chaz S2 review).
    The gait_variant is present -- stamp_figure_register runs first in build_spans -- so a missing
    one is a planner-order bug, not a render fallback (L021)."""
    assert gv is not None, (
        "a figuration spec reached attach_register_plan with no gait_variant; the figure register "
        "trajectory (stamp_figure_register) must run in build_spans before the register plan.")
    return replace(gv, walk_targets=targets, walk_window=windows)


def _body_floor(*, script: RegisterScript, plan, voice: int) -> int | None:
    """The BODY's floor as the PLAN states it (#0417): the lowest per-bar window low the solved
    script gives *voice* over bars 1..`body_bars` -- the close is APPENDED past those, so this is
    the register the piece lived in before it. None when the script windows none of them.

    It is the bound the frame does not carry: `gather` is a centre-relative marginal (the close
    bar's centre against the body bars' mean) and `home` is a band, so neither states a floor --
    measured, the invention lower voice's `home` is 54-58 against realised body floors of 38-47,
    while these window lows track the realised floor to a few semitones."""
    lows = [w.lo for w in (script.window(voice=voice, bar=bar, bar_length=plan.bar_length,
                                         onset=(bar - 1) * plan.bar_length)
                           for bar in range(1, plan.body_bars + 1)) if w is not None]
    return min(lows) if lows else None


def _stamp_close_handover(*, plan, frame: RegisterFrame, script: RegisterScript,
                          scoring: Scoring, request: FinalCadenceRequest | None, tracer):
    """Stamp the frame's per-voice gather target AND the body's own floor onto the final RETRIEVED
    cadence spec.

    The gather target is the close's REGISTER (register_authority.md S4.5, S5 handover Phase 1):
    the corpus close register the gesture is seated toward, an idiomatic drop from the body rather
    than the compass floor. The body floor is the BOUND that target cannot express (#0417): a
    centre-relative marginal cannot reproduce the joint fact Bach honours, which is that the close
    lands AT the body's floor and essentially never beneath it. One is the aim and the other is
    the window it is taken inside, so they do not compete (L017).

    A no-op unless the final cadence is a retrieved gesture whose outer voices the frame covers;
    template finals are floored by their own planner (`cadence_planner_octaves`) and off-frame
    voices are left untouched. A retrieved final the floor leaves no seat is re-walked here, at plan
    time and before any render, to the next one of its draw that has one (`refloor_final`, #0417)."""
    if not plan.cadences:
        return plan
    final = max(plan.cadences, key=lambda c: c.bar)
    if final.retrieved is None:
        return plan
    layout = from_scoring(scoring=scoring)
    target = frame.gather.target_by_voice
    if layout.top not in target or layout.bass not in target:
        return plan
    floor = _body_floor(script=script, plan=plan, voice=layout.bass)
    stamped = replace(final, gather_target=dict(target), body_floor=floor, retrieved=final.retrieved
                      if request is None else refloor_final(
                          request=request, drawn=final.retrieved, body_floor=floor, tracer=tracer))
    cadences = [stamped if c is final else c for c in plan.cadences]
    return replace(plan, cadences=cadences)


def _canon_plan(*, plan, scoring: Scoring, brief, tracer) -> RegisterPlanResult:
    """Canon is by-construction register: one tonic-anchored band, no events, OK-by-exemption
    (S4.7). The band IS the proof object; the ledger emits zero rows."""
    assert brief.canon is not None, (
        "_canon_plan reached with brief.canon None; run_register_plan gates the canon path on "
        "brief.canon is not None (the `canon:` lock IS the degenerate-path membership signal).")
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
    # Surface the actual validation result on the trace, never a hardcoded () (a canon-script
    # violation would otherwise silently vanish, #0342). Canon is by-construction OK-by-exemption
    # (S4.7) with an EMPTY ledger, so the seam checks are vacuous and this is () today -- but the
    # trace now tells the truth if that ever changes. report_only=True: canon never gates. Its
    # regime is `legacy` (S4.6), not `script`: the by-construction band does NOT gate a walk seam.
    violations = validate_register_plan(ledger=(), script=script, frame=frame, scoring=scoring,
                                        bar_length=plan.bar_length, report_only=True)
    trace_register_plan(script=script, frame=frame, bar_length=plan.bar_length,
                        violations=violations, regime="legacy", tracer=tracer)
    return RegisterPlanResult(script=script)
