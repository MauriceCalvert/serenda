"""The driver's register plan step (register_authority_specs.md S4, S4.8 wiring).

One call the driver makes right after the plan is built, before any note is rendered: read the
plan's frame (drawn by `formal_planner.plan` before the spans, S1.0 C8), classify the events, solve
the script, assert its PRESENCE against the planned textures (`register_presence`, S1.4 B3: a T seat's
walk is None, the runner unscripted), build + validate (report-only) the ledger, run the ladder if it
reports anything, and trace the planned table. The script is READ: its walk seats are stamped onto the
spun spans' lane door (`GaitVariant.lanes`, S1.0 C14), the spun seat's input, and the close handover
stamps the frame's gather and the script's body floor onto the final retrieved cadence (C17). On the dark imitative chain the ledger only
reports -- the ladder never climbs there, only its entry line is traced -- and only the scripted chain's
gate refuses. Membership
is DATA, never a genre name in code (M010, finding #0339): a genre that declares
`register_slice:` in its YAML draws the hull of that slice; the canon takes the degenerate exempt
path off its `canon:` lock (S4.7); every other genre returns None (its register authority joins
at a later stage). This module is the single production caller that satisfies
the S4.8 wiring gate for classify_events/solve_register_script/build_seam_ledger/
validate_register_plan/apply_ladder (and, through the tracer, RegisterScript.window); draw_frame's is
`formal_planner.plan`.
"""
from dataclasses import dataclass, replace

from canon.canon_band import dux_band
from common.domain import GeneratedSubjectPair, Scoring
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterFrame,
                                    RegisterScript)
from planner.cadence_final_draw import FinalCadenceRequest, refloor_final
from planner.plan_invariants_register import validate_register_plan
from planner.register_events import classify_events
from planner.register_frame_load import load_register_frame
from planner.register_ladder import apply_ladder
from planner.register_lanes import plan_lanes, stamp_lanes
from planner.register_ledger_build import build_seam_ledger
from planner.register_presence import assert_presence
from planner.register_rank_bounds import reach_bounds_by_voice
from planner.register_script_solve import solve_register_script
from planner.register_trace import trace_register_plan


@dataclass(frozen=True)
class RegisterPlanResult:
    script: RegisterScript          # the frame is the plan's own (`FormalPlan.register_frame`, S1.0 C8)


def run_register_plan(*, plan, scoring: Scoring, brief, tracer,
                      pair: GeneratedSubjectPair | None = None) -> RegisterPlanResult | None:
    """Solve + validate the register plan on the plan's frame (drawn in formal_planner, S1.0 C8); None where the
    genre draws no frame.

    `pair` is the imitative chain's material: its entries claim their own lines' reach
    (`entry_material_reach`), so the plan must be handed the pair that sounds them."""
    if brief.canon is not None:
        return _canon_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer)
    if not brief.draws_register_frame:
        return None
    slice_dir = brief.register_slice
    frame: RegisterFrame | None = plan.register_frame
    assert frame is not None, (
        f"{brief.genre} declares register_slice {slice_dir!r} but its plan carries no register frame: "
        f"formal_planner.plan draws it before the spans (S1.0 C8) -- a plan built without it cannot be scripted")
    events = classify_events(figurations=plan.figurations, entries=plan.entries,
                             episodes=plan.episodes, grid=plan.harmonic_grid,
                             total_bars=plan.total_bars, bar_length=plan.bar_length)
    artefact = load_register_frame(slice_name=slice_dir)
    m4 = reach_bounds_by_voice(artefact=artefact, scoring=scoring)
    script = solve_register_script(frame=frame, events=events, figurations=plan.figurations,
                                   entries=plan.entries, episodes=plan.episodes,
                                   grid=plan.harmonic_grid, scoring=scoring,
                                   total_bars=plan.total_bars, bar_length=plan.bar_length,
                                   pair=pair, reach_bounds=m4 if plan.figurations else None)
    # PRESENCE (prelude_voices.md S4.5, S1.4 B3): the solved script keeps the texture's seats -- the runner
    # unscripted, a non-runner None exactly where its seat is T. Asserted HERE, before the ledger and the first
    # validate, so a presence defect is named by its own rule and never first enters the ladder as a `reentry`
    # row its terminal rung could refuse. The ladder builds its spans once through the same span builder and its
    # rungs only trim candidates or edit events, so its script keeps presence by construction. Vacuous where no
    # figuration span exists (the imitative chain); the canon path returned above.
    assert_presence(script=script, figurations=plan.figurations)
    ledger = build_seam_ledger(script=script, events=events, frame=frame, scoring=scoring,
                               m4_bounds=m4, bar_length=plan.bar_length, figurations=plan.figurations,
                               grid=plan.harmonic_grid)
    violations = validate_register_plan(ledger=ledger, script=script, frame=frame,
                                        scoring=scoring, bar_length=plan.bar_length,
                                        report_only=True)
    # The LADDER belongs to the gating regime (Q1, below). Its rungs change the DP's input and
    # its terminal rung REFUSES the seed (L030), which is a proportionate answer for a plan a
    # renderer reads and an indefensible one for a plan nothing reads: the imitative chain is
    # dark, and a piece may not be thrown away because a diagnostic could not be proved (the ladder's
    # docstring says so since S1.0 C24; before, it read the other way, predating Q1). Measured on the
    # imitative chain once its windows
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
                                   m4_bounds=m4, bar_length=plan.bar_length, figurations=plan.figurations,
                                   grid=plan.harmonic_grid)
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


def attach_register_plan(*, plan, scoring: Scoring, brief, tracer,
                         final_request: FinalCadenceRequest | None,
                         pair: GeneratedSubjectPair | None = None):
    """Run the register plan, then stamp its LANE DOOR (`register_lanes`, S1.0 C14 -- the walk voice's
    seat and window per chord window, S13.7's per-bar walk pair) onto the figuration specs so the spun
    seat and second voice read them -- the figure keeps its trajectory, only the walk/support voice is
    scripted at S2. Returns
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
    lanes = plan_lanes(script=result.script, figurations=plan.figurations, scoring=scoring,
                       total_bars=plan.total_bars, bar_length=plan.bar_length)
    return replace(plan, figurations=[replace(fg, gait_variant=stamp_lanes(gv=fg.gait_variant, lanes=lanes))
                                      for fg in plan.figurations])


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

    A no-op unless the final cadence is a retrieved gesture whose every seated voice the frame's gather
    covers (every seated part, S1.0 C17 -- the outer two before it);
    template finals are floored by their own planner (`cadence_planner_octaves`) and off-frame
    voices are left untouched. A retrieved final the floor leaves no seat is re-walked here, at plan
    time and before any render, to the next one of its draw that has one (`refloor_final`, #0417)."""
    if not plan.cadences:
        return plan
    final = max(plan.cadences, key=lambda c: c.bar)
    if final.retrieved is None:
        return plan
    target = frame.gather.target_by_voice
    if not all(v in target for v in scoring.assignments):
        return plan
    assert scoring.formation is not None, (
        "the close floor is the foundation's (S39), but this scoring carries no formation; score the piece from its "
        "formation binding (driver_scoring.scoring_from_formation)")
    floor = _body_floor(script=script, plan=plan, voice=scoring.formation.foundation())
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
