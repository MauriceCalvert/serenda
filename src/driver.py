"""Composition driver -- brief in, .brief/.note/.mid/.trace out (v1 item 5).

The .brief is written first, at the subject draw, before planning and the body can refuse the
piece (#0377): a rejected compose still names what it drew. It is re-written after the body with
the subject that played (a woven piece's first certified subject, ``driver_weave.plannable``).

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
import functools
import logging
from fractions import Fraction
from pathlib import Path

from brief.brief_resolver import resolve
from common.constants import (
    CADENCE_TEMPLATES_PATH, HUMANISATION_DEFAULT_STYLE, MIN_BODY_BARS, PIECE_CADENCE_SPAN_PREFIX,
)
from common.domain import (
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)
from common.domain_realisation_entry import WovenRecord
from composition_model import get_model
from composition_model.base import CompositionModel
from humanisation.engine import Humaniser, REAL_HUMANISER
from mix.consort import ConsortMix
from checker.piece_checker import PieceFault, PieceSpan
from exordium.exordium_writer import (
    MidiWriter,
    NoteWriter,
    NOTE_WRITER,
    REAL_MID_WRITER,
)
from planner import formal_planner
from planner.cadence_final_draw import appended_close_bars
from planner.register_driver_step import attach_register_plan
from planner.episode_lines import plan_episode_lines
from planner.spun_lines import plan_spun_lines
from scorer.evaluation_scorer import PieceScores
from theory.metre import bar_length
from tracer import Tracer

# Public surface re-exported from the siblings (byte-for-byte API stability).
from driver_scoring import (
    AFFECTS_DIR,
    GENRES_DIR,
    _effective_humanise_profile,
    resolve_tension_curve,
    scoring_from_formation,
)
from driver_spans import (
    first_vertical_within,
    last_vertical_before,
    _phrase_bounds,
    plan_spans,
)
from driver_reprise import _expand_reprise_articulation, _expand_reprises
from driver_sidecar import (
    build_humanise_sidecar,
    humanise_events_and_articulation_from_sidecar,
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
    _start_tracer,
    stamp_notes,
)
from driver_resolve import _resolve_scoring
from driver_outputs import _OutputPaths, _write_brief, _write_outputs
from driver_refusal import writes_trace_on_refusal
from composition_model.woven import is_woven
from driver_route import shorter_route
from driver_weave import Replan, block_refusal, form_refusal, plannable, sounded_strettos, walks_subjects, weave_body
from driver_weave_attempt import certify
from driver_woven_attest import attest_woven
from entry.entry_renderer import rendered_strettos
from playability.breath import apply_breaths
from driver_breath_admit import breath_admits

_logger: logging.Logger = logging.getLogger(__name__)

def _breath_exempt_spans(*, plan: FormalPlan, spans: list[PieceSpan], bl: Fraction,
                         ) -> tuple[tuple[Fraction, Fraction], ...]:
    """[lo, hi) onset spans the breath pass leaves untouched: every verbatim retrieved cadence gesture (real Bach,
    with its own phrasing) and every span the checker holds to the CADENCE standard (a planned cadence's window,
    ``PIECE_CADENCE_SPAN_PREFIX``, template or retrieved) -- a breath clipped there can part a dissonance from its
    stepwise resolution, which the checker then reads unprepared, an ERROR inside a cadence (trio_sonata C 10 bar 16:
    the flute's breath on the C6 seventh of a stamped cadence; plan_fidelity_spec.md S35)."""
    return tuple(sorted({((c.bar - c.bars) * bl, c.bar * bl) for c in plan.cadences if c.retrieved is not None}
                        | {(s.start, s.end) for s in spans if s.name.startswith(PIECE_CADENCE_SPAN_PREFIX)}))


def _render_body_stages(
    *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
    scoring: Scoring, model: CompositionModel, bl: Fraction, spans: list[PieceSpan],
    all_notes: list[Note], tracer: Tracer,
) -> tuple[tuple[tuple[Fraction, Fraction], ...], FormalPlan, WovenRecord | None]:
    """Populate ``all_notes`` with the body (and cadences and episodes) and return the directed
    free-tail spans with the plan the rest of the compose reads. The woven 3-voice sinfonia lays its whole
    surface at once (weave_realise, S4.4) from the certified subject (``driver_weave.weave_body``), and its plan
    comes back carrying the parts each DEPLOYED stretto sounded (``driver_weave.sounded_strettos``,
    nvoice_parts.md S10.6 item 150), which only the mix reads; every other genre (invention included)
    keeps the block realizer + shared cadences + adaptive episodes, byte-for-byte, and its plan comes back
    carrying the lead and companion each planned stretto sounded on (``entry_renderer.rendered_strettos``,
    items 164-165; unchanged where it plans none), which again only the mix reads.
    ``all_notes.sort`` canonicalises order, so which stage appends first is not output-bearing."""
    if is_woven(brief=brief, pair=pair):
        assert pair is not None  # is_woven guarantees it; for the type checker
        strettos, record = weave_body(brief=brief, plan=plan, pair=pair, scoring=scoring, all_notes=all_notes,
                                      tracer=tracer)
        plan = sounded_strettos(plan, strettos)
        # The unified close (S5.10, docs/Tier3_Design/unified_close.md): the weave lays only the
        # BODY; the SHARED cadence stage stamps the final -- an N-voice retrieved Bach close -- after
        # it. The close engine (close_append, at plan time) already placed the plan's final cadence
        # past the body, so this stamps it in the appended bars. Episodes are woven into the body, so
        # only the cadence stage runs on the woven path (no adaptive episode render).
        # The weave PLACED every interior cadence (weave.weave_stamp: each part seated on its own line, the chord filled),
        # so the stage stamps only the final, past the body.
        final_only = dataclasses.replace(plan, cadences=[c for c in plan.cadences if c.bar > plan.body_bars])
        _render_cadences(plan=final_only, brief=brief, scoring=scoring, all_notes=all_notes, tracer=tracer)
        return (), plan, record
    all_notes.extend(stamp_notes(
        plan=plan, brief=brief, pair=pair, scoring=scoring, model=model, bar_length=bl, tracer=tracer))
    free_tail_spans: tuple[tuple[Fraction, Fraction], ...] = _render_episodes(
        plan=plan, spans=spans, brief=brief, pair=pair, scoring=scoring, bl=bl,
        all_notes=all_notes, tracer=tracer)
    return free_tail_spans, rendered_strettos(plan), None


@dataclasses.dataclass(frozen=True)
class ComposeResult:
    plan:       FormalPlan
    notes:      list[Note]
    faults:     list[PieceFault]
    scores:     PieceScores
    note_path:  Path | None
    mid_path:   Path | None          # the SCORE render (mechanical, signed surface sounded)
    trace_path: Path | None
    # The subject pair that PLAYED (a woven piece's first certified one), carrying its certified
    # capabilities (`invertible_at`, `stretto_offsets`, `inversion_stretto_offsets`) -- the
    # device attestation reads them to know which scheduled devices this subject owes
    # (duetto_genre.md S4.2, #0370). None only for a Form that states no subject.
    pair:       GeneratedSubjectPair | None
    human_mid_path: Path | None = None  # the PERFORMANCE render (humanised + dialects + mix)
    musicxml_path: Path | None = None
    lilypond_path: Path | None = None
    pdf_path: Path | None = None         # LilyPond PDF of the engraved .ly (pdf=True)
    # The resolved inputs, surfaced so an edge tool (the publisher) can re-engrave
    # the SAME score with its own header/date without re-resolving the brief.
    brief:      ResolvedBrief | None = None
    scoring:    Scoring | None = None
    tempo:      int | None = None
    # The committed library subject the piece PLAYED -- the pair's `source_stem`, a woven piece's first
    # certified one -- which the .brief records as `drawn_subject`. None when no library row
    # produced the subject: a Form that states none, or a subject composed on demand.
    drawn_subject: str | None = None
    # The woven body's REALISATION RECORD (plan_fidelity_spec.md S4): what each planned fact became and every
    # recorded deviation. None off the woven path.
    woven: WovenRecord | None = None


def _scheduled(*, brief: ResolvedBrief, model: CompositionModel, scoring: Scoring,
               total_bars: int | None) -> ResolvedBrief:
    """*brief* with its body request (`schedule_bars`): the `--bars` total less the appended final close, refused below
    MIN_BODY_BARS, or None where no total was asked (the Form schedules its own)."""
    if total_bars is None:
        return dataclasses.replace(brief, schedule_bars=None)
    close_span: int = appended_close_bars(
        request=model.final_cadence_request(brief=brief, scoring=scoring),
        templates_path=CADENCE_TEMPLATES_PATH)
    body_request: int = total_bars - close_span
    assert body_request >= MIN_BODY_BARS, (
        f"--bars {total_bars} leaves a body of {body_request} once the "
        f"{close_span}-bar final close is taken off, below MIN_BODY_BARS "
        f"({MIN_BODY_BARS})"
    )
    return dataclasses.replace(brief, schedule_bars=body_request)


def _planned(*, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, curve: str,
             model: CompositionModel, tempo: int, tracer: Tracer) -> FormalPlan:
    """compose's PLAN for *pair*, everything it states traced into *tracer*: the formal plan, then the register plan,
    the spun lines and the plan-time episodes. compose plans the drawn pair with it; a woven piece's plan walk plans
    each subject it ranks through with it (his R17, 2026-10-05: a subject's pair-derived plan facts are its own), so
    the plan a piece plays is always its own subject's."""
    plan: FormalPlan = formal_planner.plan(
        brief=brief, pair=pair, scoring=scoring, tension_curve=curve, tracer=tracer, model=model)
    tracer.trace_plan(plan=plan, affect=brief.affect, tempo=tempo, metre=brief.metre)
    # Register authority (register_authority_specs.md S13.7): read the frame the planner drew (formal_planner,
    # S1.0 C8), classify events, solve the per-bar script, validate + gate the WALK-voice ledger, trace the
    # planned table --
    # then stamp the walk voice's seat per chord window onto the figuration specs' DEDICATED lane
    # door, `GaitVariant.lanes` (S1.0 C14; NOT `bass_targets` -- Chaz S2 review) so the spun seat reads
    # it, and stamp the frame's gather target onto the final retrieved cadence (close handover,
    # S4.5). The FIGURE keeps its trajectory; only the walk/support voice is scripted at S2. The walk
    # stamp reaches every spun-path genre (a Form requiring a texture preset), each of which declares a
    # slice (prelude, praeludium, and prelude_arch since S1.1a, prelude_voices.md S10 -- the spun seat
    # and peer refuse a lane-less span);
    # the close handover every slice genre, the invention included; canon's degenerate frame (S4.7) and
    # every other genre (a None return) leave `plan` unchanged.
    # Attach the register plan. The plan arrives with its final cadence already APPENDED past the
    # body by the close engine (close_append, at plan time -- S5.10 as built, unified_close.md
    # Stage 3), for every genre alike.
    plan = attach_register_plan(
        plan=plan, scoring=scoring, brief=brief, tracer=tracer, pair=pair,
        final_request=model.final_cadence_request(brief=brief, scoring=scoring))
    # Fill 2 (figure_memory.md S3.5, S4.1): every spun span's principal planned into the line-plan door, right after
    # the register plan -- the identity on a plan with no spun span.
    plan = plan_spun_lines(plan=plan, scoring=scoring, brief=brief)
    # The imitative episodes realised at PLAN time (M3a, output/nvoice_parts/m3/design.md S3.2): every episode of a
    # block-path plan over the stamps and the earlier episodes, stored as the plan's doors the body render emits;
    # the identity on a woven plan and on a plan with no episode.
    return plan_episode_lines(plan=plan, scoring=scoring, brief=brief, pair=pair, model=model, tracer=tracer)


@writes_trace_on_refusal
def compose(
    brief_dict: dict,
    output_dir: Path | None = None,
    tempo_bpm: int | None = None,
    total_bars: int | None = None,
    trace: bool = True,
    humanise_profile: str | None = HUMANISATION_DEFAULT_STYLE,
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
    `humanise_profile` (a style, e.g. "baroque", or an "instrument/style" whose
    instrument half is not read: each part is humanised as its binding row's
    `profile:`, a consort's or the default binding's) shapes it, and each
    voice's MIDI dialect and the consort mix ride it. The
    composition notes, the .note file, the checker and the scorer all keep
    the mechanical, SIGNED surface. Pass `humanise_profile=None` to skip
    the performance render.

    Each voice's MIDI dialect (perf-render spec) is its PATCH's, declared by the
    instrument mix its consort seats it on (`target:` and `keyswitch:`), never passed
    in: a `cc`-mode dialect (VPO, the Philharmonia cello) makes the rendered .mid carry
    that voice's dynamic curve as its dynamic CC, pinned attacks and its own switch
    keys; a `velocity`-mode dialect (VCSL: the harpsichord, organ, recorders) emits no
    CC. A genre with no consort writes no dialect at all -- the keyboard corpus path,
    byte-identical. The .note and the guards are untouched either way -- only the
    rendered .mid changes. (The `target` parameter, one operator-chosen dialect for
    every voice, was retired 2026-09-29: the Philharmonia cello landing, phase B.)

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
        brief=brief_dict if tempo_bpm is None else {**brief_dict, "playback_tempo_bpm": tempo_bpm},
    )
    tempo: int = brief.playback_tempo_bpm if brief.playback_tempo_bpm is not None else brief.tempo_bpm
    curve: str = resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect)
    # The binding resolution also DERIVES the effective humanise profile from its rows'
    # `profile:` (operator ruling 2026-08-24; the default binding's too since K9b), so
    # `--consort organ` humanises as organ with no matching --humanise. The binding and its
    # placeholder parts ride to the writer, which builds the `.formation` sidecar from them (K9c).
    scoring, consort_mix, humanise_spec, binding, placeholders = _resolve_scoring(
        brief=brief, humanise_profile=humanise_profile,
    )

    tracer, trace_name = _start_tracer(
        brief=brief, output_dir=output_dir, trace=trace, tempo=tempo,
    )

    # The Form-axis grammar decides whether a subject pair is generated:
    # the imitative model generates its piece-clean pair (its own pair gate,
    # v1.3 item 11, means every caller sees the subjects the pipeline
    # composes) and the canon Forms draw theirs; periodic, device_schedule and
    # prelude_arch open cold with no subject (prelude_probe.md S4, PD-2; design
    # doc retired at 6d27e2b8). Registry dispatch, not a branch.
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
    # exactly N. What comes off is the FINAL cadence's own span -- the close the engine
    # actually appends (close_append) -- drawn here from the model's one statement of its
    # final (`final_cadence_request`), which the model's spine then builds the SAME final
    # from; the final draws off its own seeded stream, so its span is known before the body
    # (#0346). `formal_planner.plan` asserts the spine appended exactly that span.
    #
    # It is a brief-level property so every planning seam of a device_schedule model
    # (body_bars, plan_spine, build_spans) reads the SAME target and the
    # length-targeted walk is deterministic (A005); None -> the length is the model's
    # own, derived or drawn. Only the device_schedule model walks to the target; the
    # other models ignore `schedule_bars`.
    brief = _scheduled(brief=brief, model=model, scoring=scoring, total_bars=total_bars)

    # The draw record (D003, #0377): the .brief names the subject this seed drew BEFORE planning
    # and the body can refuse the piece, so a rejected compose is self-describing and reproducible.
    _write_brief(output_dir=output_dir, trace_name=trace_name, brief=brief, pair=pair)

    # The PLAN, one function of the brief and the pair (`_planned`), so every subject a woven piece ranks through is
    # planned the same way (his R17, 2026-10-05; `driver_weave`). A woven piece plans its first subject the planner
    # can plan and the certificate covers (`plannable`), every other piece its drawn pair; either way the plan traces
    # as it always did.
    replan: Replan = functools.partial(_planned, brief=brief, scoring=scoring, curve=curve, model=model, tempo=tempo)
    plan: FormalPlan
    if is_woven(brief=brief, pair=pair):
        assert pair is not None  # is_woven guarantees it; for the type checker
        found = plannable(brief=brief, pair=pair, replan=replan, model=model, tracer=tracer,
                          certify=functools.partial(certify, brief=brief, scoring=scoring))
        if found is None:
            # The route is a condition of the development's draw (`driver_route`): a drawn three-key route no subject
            # can plan is drawn again one key shorter -- the whole compose, so the .brief records the pin (D003).
            shorter: dict | None = shorter_route(brief_dict=brief_dict, brief=brief)
            assert shorter is not None, form_refusal(brief)
            _logger.info("weave: route %s seats no development; drawn again one key shorter",
                         "-".join(brief.subject_key_path))
            return compose(shorter, output_dir, tempo_bpm, total_bars, trace, humanise_profile, note_writer=note_writer,
                           mid_writer=mid_writer, humaniser=humaniser, notation=notation, annotate=annotate,
                           write_sidecar=write_sidecar, pdf=pdf, model=model)
        pair, plan, _offset = found
    elif walks_subjects(brief=brief, pair=pair):
        # The block path's plan walk (plan_execute.md S7.4.1 (C)): a subject the planner refuses -- an entry no seat of
        # the grid carries free of checker ERRORs, an episode seam left untreated -- is refused, and the next pool
        # subject is drawn and planned (`plannable` without a certificate: the planner's own refusal is the fact).
        assert pair is not None  # walks_subjects guarantees it; for the type checker
        walked = plannable(brief=brief, pair=pair, replan=replan, model=model, tracer=tracer)
        assert walked is not None, block_refusal(brief)
        pair, plan, _offset = walked
    else:
        plan = replan(pair=pair, tracer=tracer)

    bl: Fraction = bar_length(metre=brief.metre)

    all_notes: list[Note] = []
    spans: list[PieceSpan] = plan_spans(plan=plan)

    # Render the body (weave_realizer_wiring S4.4): the woven 3-voice sinfonia lays its whole
    # surface at once; every other genre keeps the block realizer + shared cadences + adaptive
    # episodes, byte-for-byte. (The #0150 cadence reseat that used to sit at the end of that list
    # went with the physical max_leap excision, `c87fa7b3` -- it was leap-keyed machinery.) Returns
    # the directed free-tail spans; the all_notes.sort below canonicalises order, so stage
    # interleaving is not output-bearing. The plan comes back too: each body writes the parts its
    # strettos sounded onto their entries (EntrySpec.sounding_parts) -- a woven one each DEPLOYED
    # stretto's, a block one each planned stretto's lead and companion -- which the mix reads. The spans are re-read
    # off the plan that comes back (the identity: `sounding_parts` is no span's input).
    free_tail_spans, plan, record = _render_body_stages(
        brief=brief, plan=plan, pair=pair, scoring=scoring, model=model, bl=bl,
        spans=spans, all_notes=all_notes, tracer=tracer,
    )
    spans = plan_spans(plan=plan)
    # ...and the pair that PLAYED: a woven piece's first certified subject, which need not be the one drawn.
    played: GeneratedSubjectPair | None = pair
    _write_brief(output_dir=output_dir, trace_name=trace_name, brief=brief, pair=played)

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
    # A cadence is never breathed inside: a verbatim retrieved one carries its own phrasing and rests (chopping it
    # mangles the resolution and can halve a stamped 32nd to an off-grid 1/64), and in any cadence window a clipped
    # dissonance loses its resolution and becomes a checker ERROR (S35).
    pre_breath: list[Note] = all_notes
    # Every breath is vetted on its window by the checker: one that adds an ERROR is not taken (driver_breath_admit).
    all_notes = apply_breaths(
        all_notes, scoring, exempt_spans=_breath_exempt_spans(plan=plan, spans=spans, bl=bl),
        admits=breath_admits(scoring=scoring, metre=brief.metre, spans=spans, retrieved=tuple(
            ((c.bar - c.bars) * bl, c.bar * bl) for c in plan.cadences if c.retrieved is not None)))
    tracer.trace_render_total(total_notes=len(all_notes))
    # Plan fidelity (plan_fidelity_spec.md S7): every planned fact of a woven piece against the final notes, each
    # breach TRACED (report mode: nothing asserts until the operator rules R1-R23; the notes are untouched).
    if record is not None:
        attest_woven(plan=plan, pair=played, record=record, pre_breath=pre_breath, notes=all_notes, brief=brief,
                     scoring=scoring, tracer=tracer)

    faults, scores = _gate_and_score(
        all_notes=all_notes, brief=brief, scoring=scoring, plan=plan,
        spans=spans, bl=bl, tracer=tracer, pair=played, free_tail_spans=free_tail_spans,
        woven=is_woven(brief=brief, pair=pair),
    )

    paths: _OutputPaths = _OutputPaths()
    if output_dir is not None:
        paths = _write_outputs(
            output_dir=output_dir, trace_name=trace_name, all_notes=all_notes,
            model=model, plan=plan, spans=spans, phrase_grid=phrase_grid,
            bl=bl, brief=brief, tempo=tempo, scoring=scoring,
            consort_mix=consort_mix, binding=binding, placeholders=placeholders,
            humanise_profile=humanise_spec,
            notation=notation, note_writer=note_writer,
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
        pair=played,
        musicxml_path=paths.musicxml_path,
        lilypond_path=paths.lilypond_path,
        pdf_path=paths.pdf_path,
        brief=brief,
        scoring=scoring,
        tempo=tempo,
        drawn_subject=played.source_stem if played is not None else None,
        woven=record,
    )
