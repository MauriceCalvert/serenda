"""The co-selection ladder: when the plan cannot be proved, the PLAN changes -- never the notes
(register_authority_specs.md S4.4b, design S4.2).

Runs when validate_register_plan reports violations on the SCRIPTED chain -- the one a render reads;
`run_register_plan` climbs it only when the plan has figuration spans (since 59cfc1a03 the dark imitative
chain reports and never refuses). ONE rung list: every rung is a change to the DP's INPUT followed by a
FULL RE-SOLVE of the chain (the ladder never edits a placement chain in place -- local plan-repair would
be the S1 disease reborn at plan time). Rungs, in order: 1 re-place the span (drop the extreme candidate),
2 relax each seam as an ENTRY (`_rung_breath`: the seam becomes an `entry` event whose carriage is named
`breath`, so the entering part takes the looser entry reach bound; it writes no rest and moves no note -- a
register-plan relaxation, never the phrase breath of stage BR, vocabulary.md; a voiceless tacet node has no
seat to relax and gets none, S1.4 B3), 3 re-schedule/drop the exchange, 4 shorten/re-step the walk
(narrow the candidate set). The ladder's spans are built ONCE by `build_dp_spans`, the first solve's span
builder, and each rung transforms the previous rung's spans only by trimming candidates or adding/dropping
events -- never a voice -- so a T walk stays a tacet node and every re-solve keeps the texture's presence by
construction (`register_presence`, asserted once after the first solve by `register_driver_step`). The ladder
then returns its last re-solve,
and only the step's GATE refuses the seed (validate_register_plan's gating assert, not report-only: a
plan-time refusal, L030); a chain
carrying subject entries refuses here instead, never a pool walk -- no scripted chain carries one today.
Live. Signature note: `m4_bounds` (to re-validate between rungs) is an S1 refinement over S4.4b,
recorded in S12.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GeneratedSubjectPair,
                           HarmonicGrid, Scoring)
from common.domain_register import RegisterEvent, RegisterFrame, RegisterScript
from planner.plan_invariants_register import validate_register_plan
from planner.register_later_windows import with_later_windows
from planner.register_ledger_build import build_seam_ledger
from planner.register_rank_bounds import ReachBounds
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import build_dp_spans
from planner.register_script_solve import assemble_script, solve_placements
from tracer import NULL_TRACER


def _trim(span: DPSpan, *, drop_high: bool, drop_low: bool) -> DPSpan:
    cands, windows = {}, {}
    for voice in span.voices:
        ordered = sorted(span.candidates[voice])
        if drop_high and len(ordered) > 1:
            ordered = ordered[:-1]
        if drop_low and len(ordered) > 1:
            ordered = ordered[1:]
        cands[voice] = tuple(ordered)
        windows[voice] = {seat: span.window[voice][seat] for seat in ordered}
    return replace(span, candidates=cands, window=windows)


def _rung_replace(*, spans, events, bar_length):
    return tuple(_trim(s, drop_high=True, drop_low=False) for s in spans), events


def _rung_breath(*, spans, events, bar_length):     # each span boundary becomes an ENTRY for its entering part (A23)
    # The entering part is the span's own (a walk span seats one); a voiceless tacet node (S1.4 B3) has none to relax.
    # The `breath` carriage names the relaxed reach bound, not a written rest: no note moves (not the phrase breath).
    breaths = tuple(RegisterEvent(kind="entry", onset=(s.bars[0] - 1) * bar_length,
                                  carriage={s.voices[0]: ("breath", "breath")})
                    for s in spans[1:] if s.voices)
    return spans, tuple(sorted(events + breaths, key=lambda e: e.onset))


def _rung_exchange(*, spans, events, bar_length):
    return spans, tuple(e for e in events if e.kind != "exchange")


def _rung_walk(*, spans, events, bar_length):
    return tuple(_trim(s, drop_high=True, drop_low=True) for s in spans), events


_RUNGS = (_rung_replace, _rung_breath, _rung_exchange, _rung_walk)


def apply_ladder(*, frame: RegisterFrame, events: tuple[RegisterEvent, ...],
                 figurations: list[FigurationSpec], entries: list[EntrySpec],
                 episodes: list[EpisodeSpec], grid: HarmonicGrid | None, scoring: Scoring,
                 total_bars: int, bar_length: Fraction, m4_bounds: ReachBounds,
                 violations: tuple[str, ...], pair: GeneratedSubjectPair | None = None,
                 tracer=NULL_TRACER) -> RegisterScript:
    """Re-solve the chain through the rungs until the plan proves clean, or refuse (L030)."""
    spans = build_dp_spans(frame=frame, figurations=figurations, entries=entries,
                           episodes=episodes, grid=grid, scoring=scoring, bar_length=bar_length,
                           pair=pair)
    # A JOINT chain (KB3.8a.2) is not laddered: a rung's trim keeps a carried principal's pin seated (identical
    # tuples), but it can still leave a node or a transition empty, and a secondary's members are chord tones no
    # octave trim repairs -- so the plan refuses here NAMING the violations the ladder was called for (KB3.8b).
    assert not any(s.secondaries for s in spans), (
        f"register ladder (L030): the plan's register script violates {list(violations)}, and the chain seats JOINT "
        f"secondary nodes (KB3.8a.2) at bars {sorted({s.bars[0] for s in spans if s.secondaries})}, which no rung "
        f"repairs -- refuse the plan; the ladder over joint nodes waits for a design that can see the joint shape")
    events_now, script = events, None
    for rung, transform in enumerate(_RUNGS, start=1):
        spans, events_now = transform(spans=spans, events=events_now, bar_length=bar_length)
        script = with_later_windows(
            script=assemble_script(spans=spans, chosen=solve_placements(spans), events=events_now,
                                   scoring=scoring, total_bars=total_bars),
            figurations=figurations, grid=grid, scoring=scoring, bar_length=bar_length)
        ledger = build_seam_ledger(script=script, events=events_now, frame=frame,
                                   scoring=scoring, m4_bounds=m4_bounds, bar_length=bar_length,
                                   figurations=figurations, grid=grid)
        residual = validate_register_plan(ledger=ledger, script=script, frame=frame,
                                          scoring=scoring, bar_length=bar_length, report_only=True)
        # Through trace_register (the persistent buffer), NOT trace_decision: the live ladder path
        # is the device-schedule prelude, which traces as a TREE -- tree mode discards `_lines` at
        # serialise, so a rung firing logged to `_lines` vanishes from the only trace that carries
        # it, defeating the S4.4b rate-review. The register footer emits `_register_lines` in both
        # modes. Fired at rung time, so these R4 lines precede the R1/R2 frame lines: a chronological
        # refinement log before the settled frame (#0342).
        # NAME the residual, not just count it: a rung that cannot prove the plan is the only
        # evidence the next reader gets, and rung 5 refuses the seed on it (L030).
        tracer.trace_register([
            f"R4 Ladder rung {rung}: {len(residual)} residual violations"
            + (f" -- {'; '.join(residual)}" if residual else "")])
        if not residual:
            return script
    assert not entries, (
        f"register plan infeasible: subject admits no placement (rungs 1-4 exhausted); "
        f"L030 -- the seed refuses, the pool is never walked. Residual: {residual}")
    return script
