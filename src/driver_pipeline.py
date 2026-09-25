"""Compose-body render stages for the driver.

Split out of ``driver`` (M008 size): the ordered stages ``compose`` runs between
resolving the brief and writing outputs -- scoring resolution, tracer start, the
subject draw (named in the trace), the cadence + episode stamp renders, and the
fault/score gate. Each stage is a verbatim
lift of the corresponding ``compose`` block; the caller keeps the exact stage order
and evaluation. ``driver`` imports these; they are internal (not re-exported).
"""
import logging
from fractions import Fraction

from cadence.cadence_renderer import render_cadence
from checker.entry_attest import attest_entries
from checker.piece_checker import (
    PieceFault,
    PieceSpan,
    check_piece,
    report_faults,
)
from common import voice_layout
from common.constants import CADENCE_TEMPLATES_PATH, KEYBOARD_DEFAULT_INSTRUMENT
from common.domain import (
    GeneratedSubjectPair,
    Instrument,
    Note,
    ResolvedBrief,
    Scoring,
    FormalPlan,
)
from composition_model import get_model
from composition_model.base import CompositionModel
from mix.consort import ConsortMix, load_consort
from episode.episode_renderer import render_episode
from planner.register_trace import trace_realized_register
from scorer.evaluation_scorer import PieceScores, score_piece
from subject_provenance import describe_subject
from tracer import Tracer, reset_tracer, set_trace_enabled
from pathlib import Path

from driver_scoring import (
    HumaniseSpec,
    keyboard_scoring,
    scoring_from_consort,
    scoring_from_instrumentation,
    _effective_humanise_profile,
)
from driver_spans import (
    _first_vertical_within,
    _last_vertical_before,
    planned_pitches_before,
    planned_pitches_within,
    planned_stamp_pitches,
)
from driver_reprise import _faults_to_trace

_logger: logging.Logger = logging.getLogger(__name__)


def _resolve_scoring(
    *,
    brief: ResolvedBrief,
    humanise_profile: str | None,
) -> tuple[Scoring, ConsortMix | None, HumaniseSpec | None]:
    """Resolve the piece's Scoring, the optional render mix, and the EFFECTIVE humanise
    profile. The consort SUPERSEDES instrumentation (operator ruling 2026-06-26): its
    planner-facing binding drives the Scoring exactly as instrumentation does (byte-identical
    .note), while its render-facing ConsortMix is carried to the writer. A `instrumentation:`
    genre or the keyboard default carries no mix (None) -- the corpus render path is unchanged.

    The consort also DERIVES the humanise instrument (operator ruling 2026-08-24): its
    per-voice `profile` is who plays, so the effective humanise profile is
    `<consort profile>/<style>` -- the caller's `humanise_profile` supplies only the style --
    and, for a consort of different instruments, one such spec per voice (ruling 2026-09-15).
    A non-consort piece keeps the caller's `humanise_profile` verbatim."""
    consort_mix: ConsortMix | None = None
    effective_profile: HumaniseSpec | None = humanise_profile
    if brief.consort is not None:
        binding, consort_mix = load_consort(
            brief.consort, voice_count=brief.voice_count)
        scoring: Scoring = scoring_from_consort(binding)
        effective_profile = _effective_humanise_profile(
            consort_mix=consort_mix, profile=humanise_profile)
    elif brief.instrumentation is not None:
        scoring = scoring_from_instrumentation(brief.instrumentation)
    else:
        scoring = keyboard_scoring(KEYBOARD_DEFAULT_INSTRUMENT, voice_count=brief.voice_count)
    _assert_compass_overlap(brief=brief, scoring=scoring)
    return scoring, consort_mix, effective_profile


def _assert_compass_overlap(*, brief: ResolvedBrief, scoring: Scoring) -> None:
    """An interweaving grammar (imitative counterpoint -- invention / ricercar;
    the three-voice sinfonia was excised 2026-06-28) needs its ADJACENT voices'
    instrument compass to overlap: the voices
    state the subject, trade it and cross, which is impossible if their registers do
    not share a band. Without overlap the voices are pinned into separate octaves
    and the generator is forced into parallel perfects (D013). Fail fast HERE,
    before generation, naming the offending pair -- rather than emit a piece the
    checker then rejects (and which no seed can rescue, because the compass, not the
    seed, is the constraint). A grammar that does not interweave declares
    `min_voice_overlap_semitones = 0` (the default) and is skipped."""
    need: int = get_model(brief.composition_model).min_voice_overlap_semitones
    if need <= 0:
        return
    voices: list[Instrument] = [
        scoring.assignments[v] for v in sorted(scoring.assignments)
    ]
    for hi_voice, lo_voice in zip(voices, voices[1:]):
        overlap: int = (
            min(hi_voice.sounding_high, lo_voice.sounding_high)
            - max(hi_voice.sounding_low, lo_voice.sounding_low)
        )
        assert overlap >= need, (
            f"In genre {brief.genre}, the voices' compass must overlap to fulfil "
            f"the grammar (interweaving counterpoint). "
            f"{hi_voice.name} ({hi_voice.sounding_low}-{hi_voice.sounding_high}) and "
            f"{lo_voice.name} ({lo_voice.sounding_low}-{lo_voice.sounding_high}) "
            f"only overlap by {overlap} semitones (need >= {need})."
        )


def output_stem(*, brief: ResolvedBrief) -> str:
    """The stem every output file of the piece *brief* composes is named by, `genre_key_seed`: stated once, for
    the tracer's trace name and for every reader that must find a composed piece's files by name (the publisher's
    staged bundle, `publisher.publish`; the nvoice stage reporters' listed cells, prelude_voices.md S10 S1.5a)."""
    return f"{brief.genre}_{brief.home_key}_{brief.seed}"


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
    ``brief.draw_offset`` is the weave's substitute-on-refuse re-draw
    (driver_weave._weave_body_substituting) and the line says so, so the LAST ``L1 Subject`` line
    names the subject that played."""
    pair: GeneratedSubjectPair | None = model.generate_pair(brief=brief, tracer=tracer)
    if pair is None:
        return None
    substitute: str = (
        f" (weave substitute, draw_offset {brief.draw_offset})" if brief.draw_offset != 0 else "")
    tracer.trace_decision(f"L1 Subject: {describe_subject(pair=pair, brief=brief)}{substitute}")
    return pair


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
        cadence_notes: list[Note] = render_cadence(
            spec=c,
            metre=brief.metre,
            templates_path=CADENCE_TEMPLATES_PATH,
            harmonic_grid=plan.harmonic_grid,
            scoring=scoring,
        )
        all_notes.extend(cadence_notes)
        tracer.trace_render_span(spec=c, notes=cadence_notes, plan=plan)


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
    """Render episodes in TIME order -- the only adaptive renderer, so by the
    time an episode renders, everything before it (stamps plus earlier episodes)
    is real sounded music. Each receives the previous music's closing vertical
    and, when the next span is a stamp, that stamp's opening vertical
    (render-ahead). Extends `all_notes` in place, exactly as the inline loop did.

    The D013 seam VERTICALS are read from that sounded music; each voice's own band
    ENDPOINTS are not (#0518). Those come from `planned_stamp_pitches` -- what the plan's
    entry and cadence stamps state -- so the carrier's register is authored rather than
    read back, and so a cadence-adjacent episode has a departure at all.

    Returns the directed FREE-TAIL spans [tail_onset, episode_end) of every episode
    that renders one (finding 0314): the gate makes the chordal third omissible over
    these spans, since a directed 2-voice transition implies its harmony rather than
    stating it -- mirroring the retrieved-cadence span exemption."""
    if not plan.episodes:
        return ()  # a figuration genre states no episode, and so asks the plan for no seam
    free_tail_spans: list[tuple[Fraction, Fraction]] = []
    stamped: tuple[tuple[int, Fraction, int], ...] = planned_stamp_pitches(
        plan=plan, pair=pair, brief=brief, scoring=scoring)
    for ep in sorted(plan.episodes, key=lambda e: e.start_bar):
        # Entered at its bar plus a preceding delayed entry's overhang (#0500); its END is the
        # bar boundary regardless, so `s.start == ep_end` still finds the next stamp.
        ep_start: Fraction = (ep.start_bar - 1) * bl + ep.start_offset
        ep_end: Fraction = (ep.start_bar - 1) * bl + ep.bars * bl
        next_stamp: PieceSpan | None = next(
            (
                s for s in spans
                if s.start == ep_end and not s.name.startswith("episode")
            ),
            None,
        )
        episode_notes: list[Note] = render_episode(
            spec=ep,
            scoring=scoring,
            bar_length=bl,
            metre=brief.metre,
            harmonic_grid=plan.harmonic_grid,
            prev_seam=_last_vertical_before(notes=all_notes, boundary=ep_start),
            next_seam=(
                _first_vertical_within(
                    notes=all_notes, start=next_stamp.start, end=next_stamp.end,
                )
                if next_stamp is not None else None
            ),
            # Each voice's own boundary pitch (bar23_register): the register the voice arrives
            # with and the one it must reach, the episode carrier's band endpoints -- taken from
            # the adjacent stamps' PLANNED lines, never from the notes rendered so far (#0518).
            arrival=planned_pitches_before(stamped, ep_start),
            departure=(
                planned_pitches_within(stamped, next_stamp.start, next_stamp.end)
                if next_stamp is not None else {}
            ),
            tracer=tracer,
            tail_span_out=free_tail_spans,
        )
        all_notes.extend(episode_notes)
        tracer.trace_render_span(spec=ep, notes=episode_notes, plan=plan)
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
    hard-fault count is ERRORS only (D012 tiers); warnings stay in the trace.

    ``woven`` marks the weave-realised surface (weave_realizer_wiring). It reads the grid's KEY
    JOURNEY -- each block is a real transposition to the key the grid sounds at its onset, so the
    planned journey is heard (#0411, weave_station_key) -- and, since 2026-09-22, the grid's
    per-slot ALTERATION: a drawn block is sounded through ``weave_alteration``, the engine's one
    raise component, so a slot's ``raised_natural_pcs`` is minted (#0411, weaver_algorithm.md sec
    2.5a). It still does not read the grid's per-slot CHORDS: it transports a certified triple, so
    its verticals answer to counterpoint, not to chord conformance. So the grid-conformance checks
    (chord_not_stated / unwarranted_chromatic against the planned slots) do not apply and the grid
    is passed as None -- and note that ``unwarranted_chromatic`` would now have a warrant to read,
    but ``chord_not_stated`` still would not, and the two travel together on one grid argument. By the same token the surface is laid as ONE
    continuous body, not rendered span-by-span, so the R016 span-boundary check does not apply
    (a stretto follower legitimately runs past its lead's entry bar); ``spans`` is still passed for
    the crossing/unison exemptions and D012 severities. Range and the counterpoint checks still gate."""
    # The realized-register rows (register_authority_specs S13.5): diagnostics only, final stream.
    trace_realized_register(script=plan.register_script, notes=all_notes, bar_length=bl,
                            grid=plan.harmonic_grid, tracer=tracer)
    voice_ranges: dict[int, tuple[int, int]] = scoring.voice_compass()
    faults: list[PieceFault] = check_piece(
        notes=all_notes,
        metre=brief.metre,
        spans=spans,
        voice_ranges=voice_ranges,
        harmonic_grid=None if woven else plan.harmonic_grid,
        check_span_boundary=not woven,
        voice_bodies=scoring.voice_bodies(),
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
        # The PLANNED runner per bar (S1.0 C18, RQ5): the repetition warning reads the voice the
        # texture seats as runner, not the piece's highest voice. Keyed on the brief's texture preset,
        # never on "has figurations" -- the canon Forms carry figurations and no texture.
        runner_by_bar=_runner_by_bar(plan=plan, brief=brief),
    )
    layout: voice_layout.VoiceLayout = voice_layout.from_scoring(scoring=scoring)  # the faults' names (S1.0 C19)
    tracer.trace_faults(faults=_faults_to_trace(
        faults=faults, metre=brief.metre, layout=layout,
    ))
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
    report_faults(faults=faults, metre=brief.metre, layout=layout)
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


def _runner_by_bar(*, plan: FormalPlan, brief: ResolvedBrief) -> dict[int, int] | None:
    """Bar -> the runner each span's planned texture seats (S1.0 C18); None for a genre with no texture
    preset. A spun-path Form stamps every span (planner.texture_plan), so a span without one is refused."""
    if not brief.texture:
        return None
    assert all(fg.texture is not None for fg in plan.figurations), (
        f"{brief.genre} names texture {brief.texture!r}, but the spans at bars "
        f"{[fg.start_bar for fg in plan.figurations if fg.texture is None]} carry no planned texture: "
        f"planner.texture_plan stamps every span of a spun-path Form")
    return {bar: fg.texture.runner for fg in plan.figurations for bar in range(fg.start_bar, fg.start_bar + fg.bars)}

