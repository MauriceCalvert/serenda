"""Compose-body render stages for the driver.

Split out of ``driver`` (M008 size): the ordered stages ``compose`` runs between
resolving the brief and writing outputs -- tracer start (scoring resolution is
``driver_resolve``'s), the subject draw (named in the trace), the stamps' sound
(``stamp_notes``), each episode's seam inputs (``episode_seam_inputs``), the episode
EMITTER (the episodes are realised at plan time, M3a), and the fault/score gate with the
breath report beside it (report mode, never gating). Each stage is a verbatim lift of the
corresponding ``compose`` block; the caller keeps the exact stage order and evaluation.
``driver`` imports these; they are internal (not re-exported).
"""
import logging
from dataclasses import dataclass
from fractions import Fraction

from cadence.cadence_renderer import render_cadence
from checker.entry_attest import attest_entries
from checker.pair_scope import PairScope, VoiceNames, formation_scope
from checker.piece_checker_hand_reach import hand_reach_faults
from checker.piece_warning_groups import group_overlapping_warnings
from playability.playability_hand_reach import reach_bodies
from playability.playability_part_reach import part_reaches
from checker.piece_checker import (
    PieceFault,
    PieceSpan,
    check_piece,
    report_faults,
)
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import (
    CadenceSpec,
    EpisodeSpec,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
    FormalPlan,
)
from common.domain_episode_line import EpisodeSeams
from composition_model.base import CompositionModel
from counterpoint.entry_seam_law import StampOpening
from planner.register_trace import trace_realized_register
from scorer.evaluation_scorer import PieceScores, score_piece
from subject_provenance import describe_subject
from tracer import Tracer, reset_tracer, set_trace_enabled
from pathlib import Path

from driver_breath import runner_by_bar, trace_breath_report
from driver_spans import (
    first_vertical_within,
    last_vertical_before,
    planned_pitches_before,
    planned_pitches_within,
    planned_stamp_pitches,
    stamp_openings,
)
from episode.render_seam_clash import seam_neighbours
from driver_foreground_recurrence import trace_foreground_recurrence
from driver_reprise import _faults_to_trace
from driver_similarity import source_fingerprint
from checker.source_similarity import similarity_faults

_logger: logging.Logger = logging.getLogger(__name__)


def output_stem(*, brief: ResolvedBrief) -> str:
    """The stem every output file of the piece *brief* composes is named by, `genre_key_seed`: stated once, for
    the tracer's trace name and for every reader that must find a composed piece's files by name (the publisher's
    staged bundle, `publisher.publish`; the nvoice stage reporters' listed cells, prelude_voices.md S10 S1.5a)."""
    return "_".join(part for part in (brief.genre, brief.variant, brief.home_key, str(brief.seed)) if part)


def _start_tracer(
    *,
    brief: ResolvedBrief,
    output_dir: Path | None,
    trace: bool,
    tempo: int,
) -> tuple[object, str]:
    """Enable tracing, reset the tracer, and open the run. Returns the tracer and
    the trace name (`output_stem`, `genre_key_seed`) used for every output file stem. `tempo` is the
    resolved playback bpm, stamped in the trace header."""
    set_trace_enabled(trace)
    tracer = reset_tracer()
    trace_name: str = output_stem(brief=brief)
    tracer.start(
        genre=brief.genre,
        affect=brief.affect,
        key=brief.home_key,
        tempo=tempo,
        output_dir=output_dir,
        trace_name=trace_name,
    )
    if brief.borrow_mine:
        # A borrowed piece must be identifiable FROM ITS OWN OUTPUT (#0292 Q3), or the next
        # session re-derives the finding from a piece that looks mined. Named at the top of
        # the trace, beside the header, rather than buried at the resolve line.
        tracer.trace_decision(
            f"BORROWED MINE: this piece composed on the {brief.borrow_mine!r} slice's mined "
            f"figures, which do NOT describe genre {brief.genre!r} (--borrow-mine)")
    return tracer, trace_name


def _draw_pair(
    *, model: CompositionModel, brief: ResolvedBrief, tracer: Tracer,
) -> GeneratedSubjectPair | None:
    """Draw *brief*'s subject pair and NAME it in the trace (D003): the committed library row
    the piece plays, or that it was composed on demand (subject_provenance.describe_subject). A
    Form that states no subject returns None and has nothing to name. A non-zero
    ``brief.draw_offset`` is the plan walk ranking on through the pool (``driver_weave.plannable``: a
    woven piece's, or a block-path imitative piece's, plan_execute.md S7.4.1 (C)) and the line says so,
    so the LAST ``L1 Subject`` line names the subject that played. The label keeps its historical
    wording on both paths: ``tools/research/note_plan.py`` parses it."""
    pair: GeneratedSubjectPair | None = model.generate_pair(brief=brief, tracer=tracer)
    if pair is None:
        return None
    substitute: str = (
        f" (weave substitute, draw_offset {brief.draw_offset})" if brief.draw_offset != 0 else "")
    tracer.trace_decision(f"L1 Subject: {describe_subject(pair=pair, brief=brief)}{substitute}")
    return pair


def cadence_notes(*, spec: CadenceSpec, plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring) -> list[Note]:
    """One cadence stamp's notes: the ONE home of a cadence's sound (the block path's `stamp_notes` and the woven
    path's `_render_cadences` both read it)."""
    return render_cadence(
        spec=spec,
        metre=brief.metre,
        templates_path=CADENCE_TEMPLATES_PATH,
        harmonic_grid=plan.harmonic_grid,
        scoring=scoring,
        homes=plan.part_homes,
    )


def _render_cadences(
    *,
    plan: FormalPlan,
    brief: ResolvedBrief,
    scoring: Scoring,
    all_notes: list[Note],
    tracer: object,
) -> None:
    """Render the deterministic cadence stamps BEFORE the episodes so the seam
    contract (#0008, OD-E) can hand each episode the adjacent stamps' verticals.
    Extends `all_notes` in place, exactly as the inline loop did."""
    for c in plan.cadences:
        notes: list[Note] = cadence_notes(spec=c, plan=plan, brief=brief, scoring=scoring)
        all_notes.extend(notes)
        tracer.trace_render_span(spec=c, notes=notes, plan=plan)


def stamp_notes(
    *, plan: FormalPlan, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
    model: CompositionModel, bar_length: Fraction, tracer: object,
) -> list[Note]:
    """The STAMPS' sound on the block path: the model's body (for the imitative model the exordium and every
    development entry), then each cadence, each traced as rendered. The ONE statement of what the stamps sound
    (L017), read by the compose's block path with its own tracer and by the plan-time episode stage
    (`planner.episode_cascades`) under a recording (M3a, output/nvoice_parts/m3/design.md S3.3)."""
    notes: list[Note] = list(model.render_body(
        brief=brief, plan=plan, pair=pair, scoring=scoring, bar_length=bar_length, tracer=tracer))
    _render_cadences(plan=plan, brief=brief, scoring=scoring, all_notes=notes, tracer=tracer)
    return notes


@dataclass(frozen=True)
class SeamInputs:
    """What one episode reads of its neighbours, as the cascade takes it (`cascade_episode`'s keywords), with its
    window. `record()` is the door's plain-data copy (`common.domain_episode_line.EpisodeSeams`)."""
    onset: Fraction
    end: Fraction
    prev_seam: dict[int, int] | None
    next_seam: dict[int, int] | None
    arrival: dict[int, int]
    departure: dict[int, int]
    entry_seam: dict[int, StampOpening]
    neighbours: tuple[Note, ...]

    def record(self) -> EpisodeSeams:
        return EpisodeSeams(
            prev_seam=None if self.prev_seam is None else tuple(self.prev_seam.items()),
            next_seam=None if self.next_seam is None else tuple(self.next_seam.items()),
            arrival=tuple(self.arrival.items()), departure=tuple(self.departure.items()),
            entry_seam=tuple((v, o.first, o.second, o.key) for v, o in self.entry_seam.items()),
            neighbours=self.neighbours)


def episode_seam_inputs(
    *, notes: list[Note], spans: list[PieceSpan], stamped: tuple[tuple[int, Fraction, int], ...], ep: EpisodeSpec,
    bar_length: Fraction,
) -> SeamInputs:
    """Episode *ep*'s seam inputs over the sounding *notes* (the stamps plus every EARLIER episode): the planned
    pair's last common vertical before it and first in the next stamp (#0008; S72), each voice's own PLANNED pitch
    either side (#0518, from *stamped*), and each voice's opening in the next stamp (fingerprints W1 S4.7c). The ONE
    home of these reads: the plan-time stage computes them over the stamps and the earlier doors, and the emitter's
    tripwire recomputes them over the sounding surface (M3a S3.3)."""
    # Entered at its bar plus a preceding delayed entry's overhang (#0500); its END is the
    # bar boundary regardless, so `s.start == ep_end` still finds the next stamp.
    ep_start: Fraction = (ep.start_bar - 1) * bar_length + ep.start_offset
    ep_end: Fraction = (ep.start_bar - 1) * bar_length + ep.bars * bar_length
    next_stamp: PieceSpan | None = next(
        (s for s in spans if s.start == ep_end and not s.name.startswith("episode")), None)
    return SeamInputs(
        onset=ep_start, end=ep_end,
        prev_seam=last_vertical_before(
            notes=notes, boundary=ep_start, lead=ep.lead_voice, follower=ep.follower_voice),
        next_seam=(
            first_vertical_within(notes=notes, start=next_stamp.start, end=next_stamp.end,
                                  lead=ep.lead_voice, follower=ep.follower_voice)
            if next_stamp is not None else None),
        # Each voice's own boundary pitch (bar23_register): taken from the adjacent stamps' PLANNED lines (#0518).
        arrival=planned_pitches_before(stamped, ep_start),
        departure=(planned_pitches_within(stamped, next_stamp.start, next_stamp.end)
                   if next_stamp is not None else {}),
        entry_seam=(stamp_openings(notes, next_stamp.start, next_stamp.end) if next_stamp is not None else {}),
        neighbours=seam_neighbours(notes=notes, onset=ep_start, end=ep_end, bar_length=bar_length),
    )


def _render_episodes(
    *,
    plan: FormalPlan,
    spans: list[PieceSpan],
    brief: ResolvedBrief,
    pair: GeneratedSubjectPair | None,
    scoring: Scoring,
    bl: Fraction,
    all_notes: list[Note],
    tracer: object,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """EMIT the episodes the plan realised (`FormalPlan.episode_lines`, written at plan time by
    `planner.episode_lines`, M3a), in TIME order, where today's render order put them: each door's trace lines,
    its notes into `all_notes`, its rendered span. By then everything before an episode -- the stamps and the
    earlier episodes -- is in `all_notes`, so the TRIPWIRE (L030) recomputes the door's seam inputs over that
    sounding surface and asserts them equal to what the plan-time stage read: a body that came to read something
    the stage writes would desynchronise the two, and the compose refuses rather than emit a mismatch.

    Returns the directed FREE-TAIL spans [tail_onset, episode_end) of every episode
    that renders one (finding 0314): the gate makes the chordal third omissible over
    these spans, since a directed 2-voice transition implies its harmony rather than
    stating it -- mirroring the retrieved-cadence span exemption."""
    if not plan.episodes:
        return ()  # a figuration genre states no episode, and so asks the plan for no seam
    assert len(plan.episode_lines) == len(plan.episodes), (
        f"the plan carries {len(plan.episodes)} episodes and {len(plan.episode_lines)} realised episode doors: a "
        f"compose path skipped the plan-time stage (planner.episode_lines.plan_episode_lines); it never renders a "
        f"piece without its episodes")
    free_tail_spans: list[tuple[Fraction, Fraction]] = []
    stamped: tuple[tuple[int, Fraction, int], ...] = planned_stamp_pitches(
        plan=plan, pair=pair, brief=brief, scoring=scoring)
    for ep, door in zip(sorted(plan.episodes, key=lambda e: e.start_bar), plan.episode_lines):
        sounding: EpisodeSeams = episode_seam_inputs(
            notes=all_notes, spans=spans, stamped=stamped, ep=ep, bar_length=bl).record()
        assert door.start_bar == ep.start_bar and sounding == door.seams, (
            f"episode at bar {ep.start_bar}: the seams it was realised against at plan time ({door.seams}) are not "
            f"the ones the sounding surface states ({sounding}) -- the stamps or an earlier episode changed after "
            f"the plan-time stage read them (L030)")
        for line in door.trace:
            tracer.trace_decision(line)
        all_notes.extend(door.notes)
        tracer.trace_render_span(spec=ep, notes=list(door.notes), plan=plan)
        if door.tail_span is not None:
            free_tail_spans.append(door.tail_span)
    return tuple(free_tail_spans)


def _gate_and_score(
    *,
    all_notes: list[Note],
    brief: ResolvedBrief,
    scoring: Scoring,
    plan: FormalPlan,
    spans: list[PieceSpan],
    bl: Fraction,
    tracer: object,
    pair: GeneratedSubjectPair | None = None,
    free_tail_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    woven: bool = False,
) -> tuple[list[PieceFault], PieceScores]:
    """The piece-level hard-fault gate (acceptance criterion 2) and the
    evaluation scorer (ruling 7: dashboard, not gate). Hard range = each voice
    clamped to the compass of the physical instrument it rides (#0074); the
    voice-crossing check is scoped on the same body topology (#0103). The scorer's
    hard-fault count is ERRORS only (D012 tiers); warnings stay in the trace. Beside the
    gate the breath report (`checker.breath_report`) measures the stretches of unbroken
    motion at the brief's tempo and traces one line; it never gates.

    ``woven`` marks the weave-realised surface (weave_realizer_wiring). It reads the grid's KEY
    JOURNEY -- each block is a real transposition to the key the grid sounds at its onset, so the
    planned journey is heard (#0411, weave_station_key) -- and, since 2026-09-22, the grid's
    per-slot ALTERATION: a drawn block is sounded through ``weave_alteration``, the engine's one
    raise component, so a slot's ``raised_natural_pcs`` is minted (#0411, weaver_algorithm.md sec
    2.5a). It still does not read the grid's per-slot CHORDS: it transports a certified triple, so
    its verticals answer to counterpoint, not to chord conformance. So the grid-conformance checks
    (chord_not_stated / unwarranted_chromatic against the planned slots) do not apply and the grid
    is passed as None -- and note that ``unwarranted_chromatic`` would now have a warrant to read,
    but ``chord_not_stated`` still would not, and the two travel together on one grid argument. The grid kinds ARE read
    on a woven surface as a REPORT (plan fidelity H3, ``checker.woven_harmony_fidelity.grid_report``, traced by
    ``driver_woven_attest``), gating nothing until the operator rules their tier (R15). By the same token the surface is laid as ONE
    continuous body, not rendered span-by-span, so the R016 span-boundary check does not apply
    (a stretto follower legitimately runs past its lead's entry bar); ``spans`` is still passed for
    the crossing/unison exemptions and D012 severities. Range and the counterpoint checks still gate."""
    # The realized-register rows (register_authority_specs S13.5): diagnostics only, final stream.
    trace_realized_register(script=plan.register_script, notes=all_notes, bar_length=bl,
                            grid=plan.harmonic_grid, tracer=tracer)
    voice_ranges: dict[int, tuple[int, int]] = scoring.voice_compass()
    # The PAIR INPUT (nvoice_parts.md S8.2): the scoring's FORMATION -- every pair of parts on one body (#0103),
    # upper first by the body's order; each part named by its label; every part bounded by its compass above.
    pairs: PairScope = formation_scope(scoring.formation)
    # The PLANNED runner per bar (S1.0 C18, RQ5): the repetition warning and the breath report read it.
    runners: dict[int, int] | None = runner_by_bar(plan=plan, brief=brief)
    faults: list[PieceFault] = check_piece(
        notes=all_notes,
        metre=brief.metre,
        spans=spans,
        voice_ranges=voice_ranges,
        harmonic_grid=None if woven else plan.harmonic_grid,
        check_span_boundary=not woven,
        pairs=pairs,
        # The OPEN STRINGS of each voice's body (#0491): the repeat-run law's one
        # discriminator, and it reads an unaccompanied bowed line alone.
        open_strings=scoring.voice_open_strings(),
        # A cadence is not derivable from the grid, so the rooting check is told
        # where they are (bar -> absolute onset, a same-unit conversion).
        cadence_onsets=tuple((c.bar - 1) * bl for c in plan.cadences),
        # Bars owned by a VERBATIM retrieved final are scoped out of the two
        # "planned chord" checks: the transplanted gesture is real Bach, not
        # harmony this engine generated (piece_checker_harmony._in_spans). A
        # cadence owns bars [bar - bars + 1, bar]; its onset span is
        # [(bar - bars) * bl, bar * bl).
        retrieved_spans=tuple(
            ((c.bar - c.bars) * bl, c.bar * bl)
            for c in plan.cadences if c.retrieved is not None
        ),
        # Directed free-tail spans (finding 0314): over an episode's transition to the
        # next entry the chordal THIRD is omissible (root + quality stay essential), a
        # 2-voice directed line implying rather than stating its harmony (corpus-measured).
        free_tail_spans=free_tail_spans,
        runner_by_bar=runners,
        # The plan's entry marks and rotation owners (T1d.2g): the hand-off and every-part kinds read them on the notes.
        presence_rests=plan.presence_rests,
        rotation_owners=dict(plan.rotation_owners),
        ground=plan.ground,
    )
    # One player's hands (lane C 2026-10-03): the same reading the woven veto refuses blocks by, on the final surface;
    # and each part's own hand on a keyboard body stating no hand_span (G3d per-part reach, design S5.3).
    # And the study source, where the genre's slice names one (chaconne/_readme.md S8.6): a copied run is an ERROR.
    faults = group_overlapping_warnings(faults + hand_reach_faults(
        notes=all_notes, metre=brief.metre, bodies=reach_bodies(scoring),
        parts=part_reaches(scoring))) + similarity_faults(
        notes=all_notes, fingerprint=source_fingerprint(plan_models=brief.plan_models))
    names: VoiceNames = pairs.names(present=scoring.assignments)   # the faults' names: the parts' labels (S10.6 item 87)
    tracer.trace_faults(faults=_faults_to_trace(
        faults=faults, metre=brief.metre, names=names,
    ))
    # The breath and foreground reports describe the final sounding surface.
    trace_breath_report(tracer=tracer, notes=all_notes, brief=brief, plan=plan, runners=runners)
    trace_foreground_recurrence(notes=all_notes, plan=plan, runners=runners, tracer=tracer)
    # Entry attestation (#0500): does every planned entry SOUND the line the plan owes it? Runs
    # for EVERY genre -- unlike checker.device_attest, which runs at PUBLISH only and only for a
    # genre declaring a device schedule (the duetto, and the invention since 2026-09-22), so a
    # mechanically composed piece's stretto is attested by this and nothing else. It REPORTS and
    # does not gate: the breaches are the instrument, and their severity is the operator's call.
    for line in attest_entries(plan=plan, pair=pair, notes=all_notes, woven=woven):
        _logger.warning("%s", line)
        tracer.trace_decision(line)
    # The ONE console report, on the final accepted surface. check_piece no longer
    # logs (it is an internal oracle called many times); this gate owns the display.
    report_faults(faults=faults, metre=brief.metre, names=names)
    error_count: int = sum(1 for f in faults if f.severity == "error")
    scores: PieceScores = score_piece(
        notes=all_notes,
        metre=brief.metre,
        home_key=brief.home_key,
        hard_fault_count=error_count,
        # The realised-vs-planned tension distance (#0207): closes the arc's
        # falsifiability loop -- the plan is now measured back off the notes.
        tension_plan=tuple(plan.arc.tension_curve),
    )
    tracer.trace_scores(scores=scores.as_dict())
    return faults, scores

