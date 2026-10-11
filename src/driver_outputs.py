"""Output-writing machinery for the driver: .note / .formation / .mid / notation / sidecar.

Split out of ``driver`` (M008 size): everything ``compose`` runs inside its
`output_dir is not None` block. The render-event derivation, the opt-in publication
engraving, and the performance (.human.mid) render each move here verbatim; the
caller invokes ``_write_outputs`` once, in the same place and with the same
evaluation order as the inline block. ``driver`` imports these; they are internal
(not re-exported). The bodies are byte-for-byte the historic ``driver`` code, plus the
`.formation` sidecar beside the `.note` (nvoice_parts.md S8.3, the parts core's K9c), and the
`.lines` sidecar naming a same-track chord's line note where it is not the group's lowest
(`output.note_lines`, G3d design S7.1: no such chord, no file).
"""
import dataclasses
import json
import logging
from fractions import Fraction
from pathlib import Path

from annotation.formation_line import formation_line_of_binding
from brief.brief_dump import dump_brief
from common.constants import NOTATION_OUTPUT
from common.domain import (
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
    FormalPlan,
)
from common.domain_formation import Formation
from common.domain_formation_binding import FormationBinding
from humanisation.engine import Humaniser
from humanisation.target import VoiceCurves
from mix.consort import ConsortMix
from mix.duo_trades import SeatRouting, seat_routing
from mix.duo_trades_plan import hand_offs, plan_trades
from mix.resolve import MixPlan, resolve_mix_plan
from output.engrave import engrave_score
from output.pdf_compile import compile_pdf
from output.note_lines import write_lines
from output.ornament_realise import realise_ornaments
from scorer.evaluation_scorer import PieceScores
from checker.piece_checker import PieceSpan
from exordium.exordium_writer import (
    _Event,
    MidiWriter,
    NoteWriter,
)
from midi.subject_writer import BASE_VELOCITY

from driver_reprise import _expand_reprise_articulation, _expand_reprises
from driver_scoring import HumaniseSpec
from driver_sidecar import (
    build_humanise_sidecar,
    humanise_events_and_articulation_from_sidecar,
    _build_render_curves,
)

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(frozen=True)
class _RenderEvents:
    """The mechanical + performed event streams a write pass needs, derived once
    from the composed notes so the .note, the .mid, and the sidecar all share them."""

    programs: dict[int, int]
    note_events: list[_Event]
    performed_notes: list[Note]
    score_events: list[_Event]
    reprises: list[tuple[int, int]]


@dataclasses.dataclass(frozen=True)
class _OutputPaths:
    """The output paths compose returns; None where that render was skipped."""

    note_path: Path | None = None
    mid_path: Path | None = None
    human_mid_path: Path | None = None
    musicxml_path: Path | None = None
    lilypond_path: Path | None = None
    pdf_path: Path | None = None


def _score_render_events(
    *,
    all_notes: list[Note],
    model: object,
    plan: FormalPlan,
    scoring: Scoring,
    bl: Fraction,
) -> _RenderEvents:
    """Derive the event streams for the writers. Per-voice GM programs (TV-3) are
    computed once and carried into both the rendered .mid and the sidecar (#0104).
    The .note stays mechanical + signed; the .mid SOUNDS the composed ornament signs
    (operator 2026-07-03) via deterministic trill realisation (S001). Repeats are
    performance, not composition (A004): the .note stays each-span-once, the .mid
    sounds reprised spans twice -- a no-op for the through-composed models."""
    programs: dict[int, int] = {
        v: inst.gm_program for v, inst in scoring.assignments.items()
    }
    note_events: list[_Event] = [
        _Event(
            onset=n.onset,
            duration=n.duration,
            pitch=n.pitch,
            channel=n.voice,
            velocity=BASE_VELOCITY,
        )
        for n in all_notes
    ]
    performed_notes: list[Note] = realise_ornaments(
        notes=all_notes, grid=plan.harmonic_grid,
    )
    score_events: list[_Event] = [
        _Event(
            onset=n.onset,
            duration=n.duration,
            pitch=n.pitch,
            channel=n.voice,
            velocity=BASE_VELOCITY,
        )
        for n in performed_notes
    ]
    reprises: list[tuple[int, int]] = model.reprise_bars(plan=plan)
    score_events = _expand_reprises(
        events=score_events,
        reprises=reprises,
        bar_length=bl,
    )
    return _RenderEvents(
        programs=programs,
        note_events=note_events,
        performed_notes=performed_notes,
        score_events=score_events,
        reprises=reprises,
    )


def _seat_routing(*, events: _RenderEvents, plan: FormalPlan, formation: Formation | None,
                  bl: Fraction) -> SeatRouting | None:
    """The trade pairs' routing of the score's sounding events onto the players' seats (`mix.duo_trades`), or None
    for a piece with no formation or one without `trades` (its `.mid` bytes are unchanged). Repeats would play the
    trades twice over expanded time; no repeating genre binds a trading formation, so one is refused."""
    if formation is None or not formation.trades:
        return None
    assert not events.reprises, (
        f"formation {formation.name!r} trades lines between players, but the piece repeats bars {events.reprises}: "
        f"the trades are planned on the written bars -- bind a formation without `trades` for a repeating genre")
    route = plan_trades(
        pairs=tuple((formation.index(a), formation.index(b)) for a, b in formation.trades),
        seat_bodies=tuple(part.body for part in formation.parts),
        lines={v: [(e.onset, e.duration, e.pitch) for e in events.score_events if e.channel == v]
               for v in range(len(formation.parts))},
        handoffs=hand_offs(entries=plan.entries, bar_length=bl), bar_length=bl)
    _logger.info("duo trades: %s", ", ".join(f"parts {e.pair} at bar {e.at / bl + 1}" for e in route.exchanges)
                 or "none")
    return seat_routing(events.score_events, route)


def _maybe_engrave(
    *,
    notation: bool | None,
    all_notes: list[Note],
    plan: FormalPlan,
    brief: ResolvedBrief,
    scoring: Scoring,
    tempo: int,
    out_stem: Path,
    scores: PieceScores,
    annotate: bool,
) -> tuple[Path | None, Path | None]:
    """Publication notation (notation_output.md): the SAME composed score, engraved
    to MusicXML + LilyPond at the IO edge. `annotate` (annotation.md) forces engraving
    on and writes the running analysis -- the tonal/rhetorical boundary marks and the
    per-voice device/passage spans (subject/answer/stretto/inversion/episode) -- into
    the LilyPond `.ly`; the plan-header dashboard is NOT engraved (it duplicates the
    .trace, operator 2026-07-18). The `.mxl` stays the clean urtext MuseScore imports
    (operator 2026-07-09). Annotation is ON by default (operator 2026-07-18); a bare
    SERENDA_NOTATION/notation override still engraves the urtext without the analysis."""
    engrave: bool = annotate or (NOTATION_OUTPUT if notation is None else notation)
    if not engrave:
        return None, None
    musicxml_path, lilypond_path = engrave_score(
        notes=all_notes, grid=plan.harmonic_grid, brief=brief,
        scoring=scoring, total_bars=plan.total_bars, tempo_bpm=tempo,
        out_stem=out_stem, plan=plan, scores=scores,
        annotate_lilypond=annotate,
        # The .mxl carries the same analysis overlay for auditioning (operator 2026-08-24):
        # a plain compose annotates BOTH backends; --publish keeps both clean urtext.
        annotate_musicxml=annotate,
    )
    _logger.info("engraved %s and %s", musicxml_path, lilypond_path)
    return musicxml_path, lilypond_path


def _write_performance_render(
    *,
    output_dir: Path,
    trace_name: str,
    events: _RenderEvents,
    plan: FormalPlan,
    spans: list[PieceSpan],
    bl: Fraction,
    brief: ResolvedBrief,
    tempo: int,
    humanise_profile: HumaniseSpec,
    humaniser: Humaniser,
    consort_mix: ConsortMix | None,
    phrase_grid: list[tuple[Fraction, Fraction, bool]],
    mid_writer: MidiWriter,
    write_sidecar: bool,
    formation: Formation,
    routing: SeatRouting | None = None,
) -> Path:
    """X.human.mid = the PERFORMANCE render: humanised timing/velocity (one profile, or one
    per voice for a consort of different instruments), each voice's MIDI dialect
    (CC curves / keyswitches: its instrument mix's target, the consort's `mixes`) and the
    consort mix's phrasing. The replay sidecar is
    built in memory to drive this render; it is written to `X.humanise.json` only
    when `write_sidecar` is set -- the lab opts in so it can re-humanise at a new
    intensity without recomposing, but the default compose/publish output omits it
    (operator 2026-07-09). The dynamic curve / articulation records are recomputed
    per intensity, not stored. The melody part is resolved on *formation*, the piece's."""
    sidecar: dict = build_humanise_sidecar(
        notes=events.performed_notes,
        plan=plan,
        spans=spans,
        bl=bl,
        metre=brief.metre,
        tempo_bpm=tempo,
        spec=humanise_profile,
        home_key=brief.home_key,
        programs=events.programs,
    )
    if write_sidecar:
        (output_dir / f"{trace_name}.humanise.json").write_text(
            json.dumps(sidecar), encoding="utf-8",
        )
    human_events, articulation_by_voice = (
        humanise_events_and_articulation_from_sidecar(
            sidecar, brief.humanisation_intensity, formation=formation, humaniser=humaniser,
        )
    )
    human_events = _expand_reprises(
        events=human_events,
        reprises=events.reprises,
        bar_length=bl,
    )
    articulation_by_voice = _expand_reprise_articulation(
        articulation_by_voice=articulation_by_voice,
        reprises=events.reprises,
    )
    render_curves: dict[int, VoiceCurves] | None = _build_render_curves(
        dialects=consort_mix.mixes if consort_mix is not None else None, events=human_events,
        articulation_by_voice=articulation_by_voice)
    render_mix: MixPlan | None = None
    if consort_mix is not None and human_events:
        render_mix = resolve_mix_plan(
            consort_mix=consort_mix,
            phrase_grid=phrase_grid,
            entries=plan.entries,
            figurations=plan.figurations,
            owners=plan.owner_schedule,
            bar_length=bl,
            tempo_bpm=tempo,
            total=plan.total_bars * bl,
            first_part=formation.first_in_order(),
        )
    human_mid_path: Path = output_dir / f"{trace_name}.human.mid"
    mid_writer.write_mid(
        events=human_events,
        metre=brief.metre,
        home_key=brief.home_key,
        path=human_mid_path,
        tempo_bpm=tempo,
        programs=events.programs,
        curves=render_curves,
        mix=render_mix,
        dialects=consort_mix.mixes if consort_mix is not None else None,
        routing=routing,
    )
    return human_mid_path


def _write_brief(
    *, output_dir: Path | None, trace_name: str, brief: ResolvedBrief,
    pair: GeneratedSubjectPair | None,
) -> Path | None:
    """Write ``<trace_name>.brief`` -- the resolved brief and the committed library row *pair*
    came from (``drawn_subject``; None when no library row produced it) -- or nothing when the
    compose has no output dir. ``compose`` calls it at the subject draw, BEFORE planning and the
    body can refuse the piece, so a rejected compose still names what it drew and reproduces
    (D003, #0377); and again after the body with the pair that PLAYED, which a woven piece's
    plan walk can take from a later draw (``driver_weave.plannable``)."""
    if output_dir is None:
        return None
    return dump_brief(
        brief, output_dir / f"{trace_name}.brief",
        drawn_subject=pair.source_stem if pair is not None else None)


def _write_formation(
    *, output_dir: Path, trace_name: str, binding: FormationBinding, placeholders: frozenset[int],
) -> Path:
    """Write ``<trace_name>.formation``: the piece's FORMATION line (nvoice_parts.md S8.3), the one piece of score
    information Bob is told beside the `.note`, built from the binding the piece was scored from and its consort's
    `placeholders` (`annotation.formation_line.formation_line_of_binding`), never by hand. `tools/bob_sheet.py`
    reads it. One line plus a trailing newline, UTF-8, written as the `.trace` is. ``_write_outputs`` calls it
    beside the `.note`, so a piece the body refuses (no `.note`) has none; the early ``_write_brief`` never does."""
    path: Path = output_dir / f"{trace_name}.formation"
    path.write_text(formation_line_of_binding(binding=binding, placeholders=placeholders) + "\n", encoding="utf-8")
    return path


def _write_outputs(
    *,
    output_dir: Path,
    trace_name: str,
    all_notes: list[Note],
    model: object,
    plan: FormalPlan,
    spans: list[PieceSpan],
    phrase_grid: list[tuple[Fraction, Fraction, bool]],
    bl: Fraction,
    brief: ResolvedBrief,
    tempo: int,
    scoring: Scoring,
    consort_mix: ConsortMix | None,
    binding: FormationBinding,
    placeholders: frozenset[int],
    humanise_profile: HumaniseSpec | None,
    notation: bool | None,
    note_writer: NoteWriter,
    mid_writer: MidiWriter,
    humaniser: Humaniser,
    scores: PieceScores,
    annotate: bool = False,
    write_sidecar: bool = False,
    pdf: bool = False,
) -> _OutputPaths:
    """Write every artifact for a run: the mechanical .note with its .formation sidecar
    (from *binding* and *placeholders*, ``_write_formation``) and, where a same-track chord's
    line note is not its lowest, its .lines sidecar (``output.note_lines.write_lines``), the score .mid, the
    opt-in publication notation, and (when a humanise profile is given) the
    performance .human.mid. `write_sidecar` additionally persists the replay
    `.humanise.json` (default off -- only the lab opts in; operator 2026-07-09).
    `pdf` compiles the engraved `.ly` to `<stem>.pdf` (default off; the CLI turns
    it on, `--no-pdf` off) -- a no-op when notation is not engraved (no `.ly`)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    events: _RenderEvents = _score_render_events(
        all_notes=all_notes, model=model, plan=plan, scoring=scoring, bl=bl,
    )
    routing: SeatRouting | None = _seat_routing(events=events, plan=plan, formation=scoring.formation, bl=bl)
    note_path: Path = output_dir / f"{trace_name}.note"
    mid_path: Path = output_dir / f"{trace_name}.mid"
    note_writer.write_note(
        events=events.note_events, metre=brief.metre, path=note_path)
    _write_formation(output_dir=output_dir, trace_name=trace_name, binding=binding, placeholders=placeholders)
    write_lines(notes=all_notes, path=output_dir / f"{trace_name}.lines")
    musicxml_path, lilypond_path = _maybe_engrave(
        notation=notation, all_notes=all_notes, plan=plan, brief=brief,
        scoring=scoring, tempo=tempo, out_stem=output_dir / trace_name,
        scores=scores, annotate=annotate,
    )
    pdf_path: Path | None = None
    if pdf and lilypond_path is not None:
        pdf_path = compile_pdf(
            ly_path=lilypond_path, out_pdf=lilypond_path.with_suffix(".pdf"),
        )
    mid_writer.write_mid(
        events=events.score_events,
        metre=brief.metre,
        home_key=brief.home_key,
        path=mid_path,
        tempo_bpm=tempo,
        programs=events.programs,
        routing=routing,
    )
    human_mid_path: Path | None = None
    if humanise_profile is not None:
        human_mid_path = _write_performance_render(
            output_dir=output_dir, trace_name=trace_name, events=events,
            plan=plan, spans=spans, bl=bl, brief=brief, tempo=tempo,
            humanise_profile=humanise_profile, humaniser=humaniser,
            consort_mix=consort_mix, phrase_grid=phrase_grid,
            mid_writer=mid_writer, write_sidecar=write_sidecar, formation=scoring.formation,
            routing=routing,
        )
    _logger.info("wrote %s, %s and %s", note_path, mid_path, human_mid_path)
    return _OutputPaths(
        note_path=note_path,
        mid_path=mid_path,
        human_mid_path=human_mid_path,
        musicxml_path=musicxml_path,
        lilypond_path=lilypond_path,
        pdf_path=pdf_path,
    )
