"""The imitative episodes realised at PLAN time, unchanged (M3a, output/nvoice_parts/m3/design.md S3.2, S3.5).

`episode_cascades` renders the stamps once (`driver_pipeline.stamp_notes`, the body's own renderers) and realises
every episode over them in time order -- the seam inputs (`driver_pipeline.episode_seam_inputs`) read over the
stamps plus every EARLIER episode's notes, exactly the set the compose's render held when that episode rendered --
by today's cascade (`episode_renderer.cascade_episode`) and finalisation (`finalise_episode`). A later layer reading
earlier FIXED layers (FM S4.5's layering contract): no renderer reads a note to choose anything, and nothing here
depends on render order. Everything is traced into recordings, so the compose's `.trace` keeps today's order.

The ONE loop: `planner.episode_lines` stores its product as the plan's doors, and the census and M3b call it rather
than restate it.

A REFUSAL raises from here now -- a body or cadence refusal inside `stamp_notes`, an episode's inside its cascade.
Today's `.trace` of a refused compose holds the stamps' lines, every earlier episode's lines and span, and the
refusing episode's history (#0377), so the handler replays exactly that onto the compose's tracer, in that order,
and re-raises unchanged; `@writes_trace_on_refusal` then writes the file as it always has.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import EpisodeSpec, FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_episode_line import EpisodeSeams
from common.constants_cadence import OPTIONAL_ORNAMENT_LIMITS
from composition_model.base import CompositionModel
from driver_pipeline import SeamInputs, episode_seam_inputs, stamp_notes
from episode.render_seam_clash import seam_clashes
from driver_spans import plan_spans, planned_stamp_pitches
from episode.episode_renderer import cascade_episode, finalise_episode
from episode.render_types import EpisodeCascade
from planner.episode_turns import episode_turn, sign_turn
from theory.metre import bar_length
from tracer import Tracer
from tracer_buffer import TraceRecording


@dataclass(frozen=True)
class EpisodeG:
    """One episode as today's cascade realises it: its spec, the cascade (`tail_span` read by the door), its
    finalised notes stably sorted by (onset, voice), the seams it read, and the trace its render wrote."""
    spec: EpisodeSpec
    cascade: EpisodeCascade
    notes: tuple[Note, ...]
    seams: EpisodeSeams
    recording: TraceRecording


def _replay(*, stamps: TraceRecording, done: list[EpisodeG], refusing: TraceRecording | None, plan: FormalPlan,
            onto: Tracer) -> None:
    """Today's order of a refused compose's trace: the stamps, each completed episode's lines then its span, the
    refusing episode's history."""
    stamps.replay(onto)
    for g in done:
        g.recording.replay(onto)
        onto.trace_render_span(spec=g.spec, notes=list(g.notes), plan=plan)
    if refusing is not None:
        refusing.replay(onto)


def _assert_seams_treated(*, ep: EpisodeSpec, inputs: SeamInputs, notes: list[Note]) -> None:
    """The episode's finalised *notes* leave no struck 2nd across either seam untreated (plan_execute.md S7.4.1 (B)/(D),
    `episode.render_seam_clash`): every path that seats a repetition refuses one, so a clash here is a path that does
    not -- a bug at that path (S2), named with its coordinates. On the block path the planner's refusal draws the next
    subject (`driver_weave.plannable`)."""
    clashes = seam_clashes(notes=notes, neighbours=inputs.neighbours, onset=inputs.onset, end=inputs.end,
                           starts=True, ends=True)
    assert not clashes, (
        f"episode at bar {ep.start_bar} ({ep.from_key}): a struck 2nd across its seam is left untreated "
        f"{[(str(f.onset), f.detail) for f in clashes]} -- the repetition or free tail that seated it reads no seam "
        f"clash (episode.render_seam_clash, plan_execute.md S7.4.1)")


def episode_cascades(*, plan: FormalPlan, scoring: Scoring, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
                     model: CompositionModel, tracer: Tracer) -> tuple[EpisodeG, ...]:
    """Every episode of a block-path *plan*, realised over the stamps and the earlier episodes, in time order."""
    stamps_trace: TraceRecording = TraceRecording()
    done: list[EpisodeG] = []
    refusing: TraceRecording | None = None
    bl: Fraction = bar_length(metre=brief.metre)
    try:  # lawcheck: L001 a refusal signals only by raising (L030); its .trace must still be written (D003); re-raised unchanged
        sounding: list[Note] = stamp_notes(plan=plan, brief=brief, pair=pair, scoring=scoring, model=model,
                                           bar_length=bl, tracer=stamps_trace)
        stamped: tuple[tuple[int, Fraction, int], ...] = planned_stamp_pitches(
            plan=plan, pair=pair, brief=brief, scoring=scoring)
        spans = plan_spans(plan=plan)
        turns_left = OPTIONAL_ORNAMENT_LIMITS[brief.ornamentation]
        for ep in sorted(plan.episodes, key=lambda e: e.start_bar):
            refusing = TraceRecording()
            inputs = episode_seam_inputs(notes=sounding, spans=spans, stamped=stamped, ep=ep, bar_length=bl)
            cascade: EpisodeCascade = cascade_episode(
                spec=ep, scoring=scoring, bar_length=bl, metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                prev_seam=inputs.prev_seam, next_seam=inputs.next_seam, arrival=inputs.arrival,
                departure=inputs.departure, entry_seam=inputs.entry_seam, neighbours=inputs.neighbours,
                tracer=refusing)
            notes: list[Note] = finalise_episode(cascade=cascade)
            _assert_seams_treated(ep=ep, inputs=inputs, notes=notes)
            if turns_left:
                host = episode_turn(notes=notes, onset=cascade.ctx.episode_onset, end=cascade.ctx.episode_end,
                                    metre=brief.metre, grid=plan.harmonic_grid, scoring=scoring, tempo_bpm=brief.ornament_tempo_bpm(score_tempo_bpm=brief.tempo_bpm))
                if host is not None:
                    notes = sign_turn(notes, host)
                    turns_left -= 1
                    refusing.trace_decision(f"L1 Optional episode turn: part {host.voice} at {host.onset}")
            ordered: tuple[Note, ...] = tuple(sorted(notes, key=lambda n: (n.onset, n.voice)))
            done.append(EpisodeG(spec=ep, cascade=cascade, notes=ordered, seams=inputs.record(), recording=refusing))
            refusing = None
            sounding.extend(notes)
    except BaseException:
        _replay(stamps=stamps_trace, done=done, refusing=refusing, plan=plan, onto=tracer)
        raise
    return tuple(done)
