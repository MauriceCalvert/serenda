"""Composition driver -- brief in, .note/.mid/.trace out (v1 item 5).

Assembly chain: resolve brief -> generate subject pair -> FormalPlan
-> render exordium (exposition) + entries + episodes + cadences ->
piece-level checker -> writers. R016 holds at every renderer boundary
(each renderer asserts it; the exordium events are truncated here at
the exposition boundary). Faults are reported and traced, never
raised (D015).

This module is a FACADE (M008 size split): the scoring builders, the
plan-derived span/seam grid, the reprise/fault transforms, the humanise
sidecar, the compose-body render stages, and the output writers live in
``driver_*`` siblings and are re-imported below, so external callers resolve
the public names from ``driver`` unchanged. ``compose`` orchestrates the
same stages in the same order as before -- byte-identical output.
"""

import dataclasses
import logging
from fractions import Fraction
from pathlib import Path

from brief.brief_resolver import resolve
from close.close_length import ClosePlan, plan_close_length
from close.close_shape import load_close_shape
from common.constants import HUMANISATION_DEFAULT_PROFILE, MIN_BODY_BARS
from common.domain import (
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model import get_model
from composition_model.base import CompositionModel
from humanisation.engine import Humaniser, REAL_HUMANISER
from humanisation.target import RenderTarget
from mix.consort import ConsortMix
from checker.piece_checker import PieceFault, PieceSpan
from exordium.exordium_writer import (
    MidiWriter,
    NoteWriter,
    NOTE_WRITER,
    REAL_MID_WRITER,
)
from planner import formal_planner
from planner.register_driver_step import attach_register_plan
from scorer.evaluation_scorer import PieceScores
from theory.metre import bar_length
from tracer import Tracer

# Public surface re-exported from the siblings (byte-for-byte API stability).
from driver_scoring import (
    AFFECTS_DIR,
    GENRES_DIR,
    _effective_humanise_profile,
    _capability_fields,
    _monophonic_instrument,
    keyboard_scoring,
    resolve_tension_curve,
    scoring_from_consort,
    scoring_from_instrumentation,
)
from driver_spans import (
    _first_vertical_within,
    _last_vertical_before,
    _phrase_bounds,
    _plan_spans,
)
from driver_reprise import _expand_reprise_labels, _expand_reprises
from driver_sidecar import (
    build_humanise_sidecar,
    humanise_events_and_labels_from_sidecar,
    humanise_events_from_sidecar,
    programs_from_sidecar,
    _build_render_curves,
)

# Internal compose-body stages + output writers (not re-exported).
from driver_pipeline import (
    _draw_pair,
    _gate_and_score,
    _render_cadences,
    _render_episodes,
    _resolve_scoring,
    _start_tracer,
)
from driver_outputs import _OutputPaths, _write_outputs
from playability.breath import apply_breaths
from weave import weave_realise

_logger: logging.Logger = logging.getLogger(__name__)

# The woven N-voice realizer (weave_realizer_wiring) drives the 3-voice imitative genre -- the
# sinfonia -- whose drawn pair carries a certified CS2 triple. Every other genre (invention, the
# figuration Forms, ...) keeps the block realizer; the switch is per-genre by construction.
_WOVEN_VOICE_COUNT: int = 3

# The weave path is ARMED: the plan-driven scheduler ``weaver.weave`` (weaver_implementation_plan.md)
# lays the raw surface, which ``weave_realise`` then breathes (grammar-rest fragmentation) and gates.
# It generalises the ear-approved ``compose_example_a`` itinerary by certification transport -- the
# replacement for the discarded arrange-only scheduler (monotony, nvoice_weave_grammar.md S3.3). The
# register adapter, deployment gate and harmonic-grid handling around it are all exercised; the final
# cadence is laid by a separate close engine, not the weave (design point 6).
_WEAVE_SCHEDULER_READY: bool = True


def _is_woven(*, brief: ResolvedBrief, pair: GeneratedSubjectPair | None) -> bool:
    """Whether this piece is realised by the weave: a 3-voice imitative genre whose pair carries a
    CS2 triple (the sinfonia), once the weave scheduler is armed. The pair-CS2 test keeps the switch
    honest -- a 2-voice pair, or a non-imitative model, never enters the triple-only weave path."""
    return (
        _WEAVE_SCHEDULER_READY
        and brief.composition_model == "imitative"
        and brief.voice_count == _WOVEN_VOICE_COUNT
        and pair is not None
        and pair.cs2_degrees is not None)


# The honest-refuse backstop for the woven substitution loop: at most this many pool subjects are
# tried before the compose refuses (operator ruling 2026-08-31). It is set ABOVE any current frame's
# consort+arch pool, so the loop -- which breaks at the FIRST assembling subject -- reaches this cap
# only when the WHOLE pool refuses the seed's journey (a genuine refuse, "choose another seed"), never
# because the cap is too low. The draw offset wraps mod the pool, so exhaustion is real, not an index.
_WEAVE_SUBSTITUTION_CAP: int = 256


def _weave_body_substituting(
    *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair,
    scoring: Scoring, model: CompositionModel, all_notes: list[Note], tracer: Tracer,
) -> GeneratedSubjectPair:
    """Weave the body, SUBSTITUTING the next pool subject when the weaver honestly refuses the current
    one (operator ruling 2026-08-31: ~40% of the certified triples do not admit a given seed's weave
    itinerary). The plan is FORM -- the entry schedule, key journey and arc, all pair-invariant across
    the frame -- so it is REUSED across the substitution (the weaver reads material from the complex,
    and a planned device it cannot deploy it substitutes plainly); only the drawn MATERIAL advances,
    via the brief's ``draw_offset``. The first pair (offset 0) is tried as passed; on a ``None`` refuse
    the loop re-draws ``pool[(seed+k)%len]`` and re-weaves, until one assembles or the pool is
    exhausted (the honest refuse, now automated instead of a bare 'choose another seed').

    Returns the pair that PLAYED -- the substitute when one was drawn -- and traces each substitution,
    so the piece names the subject it actually sounds (the ``L1 Subject`` line, the .brief's
    ``drawn_subject``)."""
    for attempt in range(_WEAVE_SUBSTITUTION_CAP):
        notes: list[Note] | None = weave_realise.realise_notes(
            pair=pair, scoring=scoring, plan=plan)
        if notes is not None:
            if attempt:
                _logger.info(
                    "weave: the draw-offset-0 subject refused the itinerary; substituted the subject "
                    "at draw_offset %d (form reused, material advanced)", attempt)
            all_notes.extend(notes)
            return pair
        pair = _draw_pair(
            model=model, brief=dataclasses.replace(brief, draw_offset=attempt + 1), tracer=tracer)
        assert pair is not None, "the imitative model always draws a pair on the woven path"
    assert False, (
        f"weave: no subject in the frame's pool admits the itinerary for seed {brief.seed} within "
        f"{_WEAVE_SUBSTITUTION_CAP} substitutions -- the frame needs weave-admissible subjects, or "
        f"choose another seed")


def _retrieved_cadence_spans(*, plan: FormalPlan, bl: Fraction) -> tuple[tuple[Fraction, Fraction], ...]:
    """[lo, hi) onset spans owned by a verbatim retrieved cadence gesture (real Bach, not engine
    output) -- the breath pass leaves these untouched."""
    return tuple(
        ((c.bar - c.bars) * bl, c.bar * bl) for c in plan.cadences if c.retrieved is not None)


def _render_body_stages(
    *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
    scoring: Scoring, model: CompositionModel, bl: Fraction, spans: list[PieceSpan],
    all_notes: list[Note], tracer: Tracer,
) -> tuple[tuple[tuple[Fraction, Fraction], ...], GeneratedSubjectPair | None]:
    """Populate ``all_notes`` with the body (and cadences and episodes) and return the directed
    free-tail spans with the pair that PLAYED (the weave's substitute when it drew one). The woven
    3-voice sinfonia lays its whole surface at once (weave_realise, S4.4),
    substituting the next pool subject on an honest weave refuse; every other genre (invention
    included) keeps the block realizer + shared cadences + adaptive episodes, byte-for-byte.
    ``all_notes.sort`` canonicalises order, so which stage appends first is not output-bearing."""
    if _is_woven(brief=brief, pair=pair):
        assert pair is not None  # _is_woven guarantees it; for the type checker
        played: GeneratedSubjectPair = _weave_body_substituting(
            brief=brief, plan=plan, pair=pair, scoring=scoring, model=model,
            all_notes=all_notes, tracer=tracer)
        # The unified close (S5.10, docs/Tier3_Design/unified_close.md): the weave lays only the
        # BODY; the SHARED cadence stage stamps the final -- an N-voice retrieved Bach close -- after
        # it. The close engine (close_append, at plan time) already placed the plan's final cadence
        # past the body, so this stamps it in the appended bars. Episodes are woven into the body, so
        # only the cadence stage runs on the woven path (no adaptive episode render).
        _render_cadences(plan=plan, brief=brief, scoring=scoring, all_notes=all_notes, tracer=tracer)
        return (), played
    all_notes.extend(model.render_body(
        brief=brief, plan=plan, pair=pair, scoring=scoring, bar_length=bl, tracer=tracer))
    _render_cadences(plan=plan, brief=brief, scoring=scoring, all_notes=all_notes, tracer=tracer)
    free_tail_spans: tuple[tuple[Fraction, Fraction], ...] = _render_episodes(
        plan=plan, spans=spans, brief=brief, scoring=scoring, bl=bl, all_notes=all_notes,
        tracer=tracer)
    return free_tail_spans, pair


@dataclasses.dataclass(frozen=True)
class ComposeResult:
    plan:       FormalPlan
    notes:      list[Note]
    faults:     list[PieceFault]
    scores:     PieceScores
    note_path:  Path | None
    mid_path:   Path | None          # the SCORE render (mechanical, signed surface sounded)
    trace_path: Path | None
    human_mid_path: Path | None = None  # the PERFORMANCE render (humanised + target + mix)
    musicxml_path: Path | None = None
    lilypond_path: Path | None = None
    pdf_path: Path | None = None         # LilyPond PDF of the engraved .ly (pdf=True)
    # The resolved inputs, surfaced so an edge tool (the publisher) can re-engrave
    # the SAME score with its own header/date without re-resolving the brief.
    brief:      ResolvedBrief | None = None
    scoring:    Scoring | None = None
    tempo:      int | None = None
    # The committed library subject the piece PLAYED -- the drawn pair's `source_stem`, after any
    # weave substitution -- which the .brief records as `drawn_subject`. None when no library row
    # produced the subject: a Form that states none, or a subject composed on demand.
    drawn_subject: str | None = None


def compose(
    brief_dict: dict,
    output_dir: Path | None = None,
    tempo_bpm: int | None = None,
    total_bars: int | None = None,
    trace: bool = True,
    humanise_profile: str | None = HUMANISATION_DEFAULT_PROFILE,
    target: RenderTarget | None = None,
    *,
    note_writer: NoteWriter = NOTE_WRITER,
    mid_writer: MidiWriter = REAL_MID_WRITER,
    humaniser: Humaniser = REAL_HUMANISER,
    notation: bool | None = None,
    annotate: bool = False,
    write_sidecar: bool = False,
    pdf: bool = False,
    model: CompositionModel | None = None,
) -> ComposeResult:
    """Compose one piece from a brief dict. Deterministic per seed.

    `tempo_bpm` overrides the playback tempo; when None (the default) the
    genre's own tempo is used (a dance carries its characteristic speed),
    falling back to DEFAULT_TEMPO_BPM for genres that declare none.

    Two .mid renders (operator ruling 2026-07-03): `X.mid` is the SCORE
    render -- mechanical timing, the engraved surface with its composed
    ornament signs sounded (deterministic trill realisation), no
    performance shaping. `X.human.mid` is the PERFORMANCE render --
    `humanise_profile` ("instrument/style", e.g. "harpsichord/baroque")
    shapes it, and the target dialect and consort mix ride it. The
    composition notes, the .note file, the checker and the scorer all keep
    the mechanical, SIGNED surface. Pass `humanise_profile=None` to skip
    the performance render.

    `target` (a RenderTarget) selects the render engine's dialect
    (perf-render spec). The default `None` is byte-identical to today: no
    CC, the keyboard corpus path. A `cc`-mode target (SINE / a GM
    soundfont) makes the rendered .mid carry the per-voice dynamic curve as
    its dynamic CC; a `velocity`-mode target (the harpsichord) emits no CC
    and stays byte-identical. The .note and the guards are untouched either
    way -- only the rendered .mid changes, and only where the target asks.

    `note_writer` (a NoteWriter, Phase 2 shell port) is the `.note` engraving
    sink; the default `NOTE_WRITER` reproduces today's engraved bytes exactly,
    and a test passes a `BufferNoteWriter` to capture the serialised text
    without touching disk. `mid_writer` (a MidiWriter) is the `.mid` render
    sink; the default `REAL_MID_WRITER` reproduces today's `.mid`, a test passes
    a `BufferMidiWriter`. The `.mid` sits past the engraving byte-guard, so
    injecting a fake never moves the `.note` bytes. `humaniser` (a Humaniser) is
    the performance pass; the default `REAL_HUMANISER` reproduces today's `.mid`,
    a test passes an `IdentityHumaniser` (base velocity, no shaping). The
    humaniser only touches the `.mid`, never the engraved `.note`.

    `write_sidecar` persists the replay `X.humanise.json` beside the render.
    Default off: the standard compose/publish output omits it (operator
    2026-07-09). The lab opts in (it re-humanises a run at a new intensity from
    the sidecar without recomposing); the sidecar is always built in memory to
    drive the performance render regardless of this flag.

    `pdf` compiles the engraved `.ly` to `<stem>.pdf` (LilyPond). Default off for
    programmatic callers; the CLI defaults it on (`--no-pdf` turns it off). It is
    a no-op unless notation is engraved (there is no `.ly` to compile otherwise).
    """
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=brief_dict,
    )
    tempo: int = tempo_bpm if tempo_bpm is not None else brief.tempo_bpm
    curve: str = resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect)
    # The consort resolution also DERIVES the effective humanise profile from the consort's
    # own instrument (operator ruling 2026-08-24), so `--consort organ` humanises as organ
    # with no matching --humanise; a non-consort piece keeps humanise_profile verbatim.
    scoring, consort_mix, humanise_profile = _resolve_scoring(
        brief=brief, humanise_profile=humanise_profile,
    )

    tracer, trace_name = _start_tracer(
        brief=brief, output_dir=output_dir, trace=trace, tempo=tempo,
    )

    # The Form-axis grammar decides whether a subject pair is generated:
    # the imitative model generates its piece-clean pair (its own pair gate,
    # v1.3 item 11, means every caller sees the subjects the pipeline
    # composes); the figuration model opens cold on figuration with no
    # subject (prelude_probe.md S4, PD-2). Registry dispatch, not a branch.
    # `model` overrides the registry lookup for a caller that must drive a model it
    # CONSTRUCTED -- the divergence study composes with a PreludeArchModel whose head
    # vocabulary is pinned to one Bach figure. Same injection shape as note_writer /
    # mid_writer / humaniser above; None keeps the registry dispatch byte-identical.
    model = model if model is not None else get_model(brief.composition_model)
    assert model.name == brief.composition_model, (
        f"caller supplied a {model.name!r} model but the brief asks for "
        f"{brief.composition_model!r}; the override replaces the registry lookup, it does "
        f"not reinterpret the brief -- fix the brief or pass the matching model")
    # The draw also NAMES the subject in the trace (D003): which committed library row, or none.
    pair: GeneratedSubjectPair | None = _draw_pair(model=model, brief=brief, tracer=tracer)

    # `--bars N` is a REQUEST, not a pin, and it means the PIECE TOTAL: N bars end to
    # end, which is what a user typing it expects (S4.4). The walk therefore aims at the
    # BODY's share and the close appends its own bars on top, so the piece comes out at
    # exactly N. Aiming the walk at N instead would produce N + close.span_bars --
    # between N + 5 and N + 26 bars -- so `--bars 32` would silently mean something
    # between 37 and 58.
    #
    # It is a brief-level property so every planning seam of a device_schedule model
    # (body_bars, plan_spine, build_spans) reads the SAME target and the
    # length-targeted walk is deterministic (A005); None -> the length is the model's
    # own, derived or drawn. AS BUILT the close engine appends the final's own span (2-3 bars,
    # close_append), not the S5.3 budget the request is narrowed by, so N is not yet exact --
    # finding #0346.
    if total_bars is not None:
        close: ClosePlan = plan_close_length(seed=brief.seed, shape=load_close_shape())
        body_request: int = total_bars - close.span_bars
        assert body_request >= MIN_BODY_BARS, (
            f"--bars {total_bars} leaves a body of {body_request} once the "
            f"{close.span_bars}-bar close is taken off, below MIN_BODY_BARS "
            f"({MIN_BODY_BARS})"
        )
        brief = dataclasses.replace(brief, schedule_bars=body_request)
    else:
        brief = dataclasses.replace(brief, schedule_bars=None)

    plan: FormalPlan = formal_planner.plan(
        brief=brief,
        pair=pair,
        scoring=scoring,
        tension_curve=curve,
        tracer=tracer,
        model=model,
    )
    tracer.trace_plan(plan=plan, affect=brief.affect, tempo=tempo)

    bl: Fraction = bar_length(metre=brief.metre)

    # Register authority (register_authority_specs.md S13.7): draw the frame, classify events,
    # solve the per-bar script, validate + gate the WALK-voice ledger, trace the planned table --
    # then stamp the walk voice's per-bar seat onto the figuration specs' DEDICATED
    # `walk_targets`/`walk_window` pair (NOT `bass_targets` -- Chaz S2 review) so the spun seat reads
    # them, and stamp the frame's gather target onto the final retrieved cadence (close handover,
    # S4.5). The FIGURE keeps its trajectory; only the walk/support voice is scripted at S2. Only
    # prelude/invention are walk-stamped; canon's degenerate frame (S4.7) and every other genre (a
    # None return) leave `plan` unchanged.
    # Attach the register plan. The plan arrives with its final cadence already APPENDED past the
    # body by the close engine (close_append, at plan time -- S5.10 as built, unified_close.md
    # Stage 3), for every genre alike.
    plan = attach_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer)

    all_notes: list[Note] = []
    spans: list[PieceSpan] = _plan_spans(plan=plan)

    # Render the body (weave_realizer_wiring S4.4): the woven 3-voice sinfonia lays its whole
    # surface at once; every other genre keeps the block realizer + shared cadences + adaptive
    # episodes + the #0150 cadence reseat, byte-for-byte. Returns the directed free-tail spans; the
    # all_notes.sort below canonicalises order, so stage interleaving is not output-bearing.
    free_tail_spans, played = _render_body_stages(
        brief=brief, plan=plan, pair=pair, scoring=scoring, model=model, bl=bl,
        spans=spans, all_notes=all_notes, tracer=tracer,
    )

    # The phrase grid (driver._phrase_bounds): the exact Fraction phrase spans the
    # render-mix lead timeline is resolved over (the performance render's
    # time-varying duck, the most-recent subject entry per phrase).
    phrase_grid: list[tuple[Fraction, Fraction, bool]] = _phrase_bounds(
        spans=spans, total_whole=plan.total_bars * bl,
    )

    all_notes.sort(key=lambda n: (n.onset, n.voice))

    # Breath enforcement (playability.breath): a wind voice releases a note early to
    # open a rest wherever a gapless run would overrun its instrument's breath
    # (VoiceCapability.breath_unit). Deterministic (A005), so it lands in the
    # engraved .note; a keyboard/string piece has no breathing voice and is
    # returned byte-identical. Runs on the FINAL stream (body + cadences +
    # episodes) BEFORE the gate/scorer and the writers, so the checker and the
    # .note both see the breathed line.
    # A verbatim retrieved cadence carries its own phrasing and rests, so the breath pass leaves it
    # untouched (chopping it mangles the resolution and can halve a stamped 32nd to an off-grid 1/64).
    all_notes = apply_breaths(
        all_notes, scoring, exempt_spans=_retrieved_cadence_spans(plan=plan, bl=bl))
    tracer.trace_render_total(total_notes=len(all_notes))

    faults, scores = _gate_and_score(
        all_notes=all_notes, brief=brief, scoring=scoring, plan=plan,
        spans=spans, bl=bl, tracer=tracer, free_tail_spans=free_tail_spans,
        woven=_is_woven(brief=brief, pair=pair),
    )

    paths: _OutputPaths = _OutputPaths()
    if output_dir is not None:
        paths = _write_outputs(
            output_dir=output_dir, trace_name=trace_name, all_notes=all_notes,
            model=model, plan=plan, spans=spans, phrase_grid=phrase_grid,
            bl=bl, brief=brief, tempo=tempo, scoring=scoring,
            consort_mix=consort_mix, humanise_profile=humanise_profile,
            target=target, notation=notation, note_writer=note_writer,
            mid_writer=mid_writer, humaniser=humaniser,
            scores=scores, annotate=annotate, write_sidecar=write_sidecar,
            pdf=pdf,
        )

    trace_path: Path | None = tracer.write(output_dir)

    return ComposeResult(
        plan=plan,
        notes=all_notes,
        faults=faults,
        scores=scores,
        note_path=paths.note_path,
        mid_path=paths.mid_path,
        human_mid_path=paths.human_mid_path,
        trace_path=trace_path,
        musicxml_path=paths.musicxml_path,
        lilypond_path=paths.lilypond_path,
        pdf_path=paths.pdf_path,
        brief=brief,
        scoring=scoring,
        tempo=tempo,
        drawn_subject=played.source_stem if played is not None else None,
    )
