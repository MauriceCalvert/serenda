"""The notation subsystem's one entry point (notation_output.md S2.1).

composed score -> build_score_source -> resolve_layout (once) -> both
backends. The resolver runs ONCE; the writers consume the identical stream
and differ only in serialisation. check_layout gates every engraving --
a malformed layout never reaches a file.
"""

import logging
import shutil
import subprocess
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from pathlib import Path

from annotation.annotation_build import build_annotation
from annotation.model import Annotation
from annotation.provenance import Provenance, brief_hash
from annotation.validate import assert_annotation_valid
from common.constants import NOTATION_POLICY_SINGLE_STAFF
from common.domain import FormalPlan, HarmonicGrid, Note, ResolvedBrief, Scoring
from output.bar_geometry import BarGeometry
from output.layout_check import check_layout
from output.layout_types import LayoutConfig, LayoutTag
from output.lilypond_writer import write_lilypond
from output.musicxml_writer import write_musicxml
from output.score_source import build_score_source
from output.score_types import NotatedNote, ScoreHeader
from output.staff_home_planned import planned_homes
from output.staff_layout import config_for, resolve_layout
from scorer.evaluation_scorer import PieceScores

_LOG = logging.getLogger(__name__)
# Read once at the IO edge, never in the pure builder (A008): the generator's
# short commit for the provenance stamp, "unknown" when git is absent.
_COMMIT_LEN: int = 7


def _gen_commit() -> str:
    """The generator's short commit SHA for the provenance stamp, read at the
    edge; "unknown" when git is unavailable (a bundle built off a checkout is
    still self-describing, minus the commit)."""
    git: str | None = shutil.which("git")
    if git is None:
        return "unknown"
    proc = subprocess.run(
        [git, "-C", str(Path(__file__).resolve().parent), "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True,
    )
    return proc.stdout.strip() if proc.returncode == 0 and proc.stdout.strip() else "unknown"


def _write_artefact_sheet(
    *, annotation: Annotation, out_stem: Path, metre: tuple[int, int],
    total_bars: int, anacrusis: Fraction,
) -> None:
    """Write `<stem>.artefacts`: where every detected dissonance artefact is, grouped by kind
    with the RAREST kind first.

    The operator judges by ear and cannot read a score, so a label engraved under a note only
    helps if he can find it: this sheet is the index into the PDF. Rarest-first because the
    common artefacts (passing, neighbour) run to dozens per piece and the point of the sheet is
    the handful that are worth hunting for. A piece with no artefacts writes no sheet."""
    if not annotation.artefacts:
        return
    geometry = BarGeometry(metre=metre, total_bars=total_bars, anacrusis=anacrusis)
    beat_len: Fraction = Fraction(1, metre[1])
    by_kind: dict[str, list[str]] = {}
    for a in sorted(annotation.artefacts, key=lambda x: (x.start, x.voice)):
        bar: int = geometry.bar_of(a.start)
        beat: Fraction = (a.start - geometry.bar_start(bar)) / beat_len + 1
        where: str = f"bar {bar:>3} beat {float(beat):>5.2f}  voice {a.voice}"
        by_kind.setdefault(a.text, []).append(where)
    lines: list[str] = [
        f"# Artefact sheet -- {out_stem.name}",
        "#",
        "# What the engine ACTUALLY produced, detected against the harmonic grid",
        "# (HarmonicSlot.chord_pcs decides chord membership; nothing here is planned).",
        "# The same labels are engraved under the notes in the PDF and as per-bar",
        "# text in the .mxl. Rarest kind first.",
        "",
    ]
    for kind, wheres in sorted(by_kind.items(), key=lambda kv: (len(kv[1]), kv[0])):
        lines.append(f"{kind.upper()}  ({len(wheres)})")
        lines.extend(f"    {w}" for w in wheres)
        lines.append("")
    out_stem.with_suffix(".artefacts").write_text("\n".join(lines), encoding="utf-8")
    _LOG.info("artefact sheet: %s", out_stem.with_suffix(".artefacts"))


@dataclass(frozen=True)
class LaidScore:
    """One composed score laid out for both backends: the notated stream, its header, the layout config, the
    resolved tags and each voice's home staff (``resolve_layout``, run ONCE and gated by ``check_layout``)."""

    stream: tuple[NotatedNote, ...]
    header: ScoreHeader
    config: LayoutConfig
    tags: tuple[LayoutTag, ...]
    homes: dict[int, int]


def laid_score(*, notes: list[Note], grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring, total_bars: int,
               tempo_bpm: int, span_marks: tuple[int, ...], anacrusis: Fraction, composed_on: str,
               composer: str | None, plan: FormalPlan | None) -> LaidScore:
    """The score source and its ONE layout (module docstring), shared by ``engrave_score`` and a multi-movement
    work's book (``output.engrave_book``)."""
    stream, header = build_score_source(
        notes=notes, grid=grid, brief=brief, scoring=scoring,
        total_bars=total_bars, tempo_bpm=tempo_bpm,
        span_marks=span_marks, anacrusis=anacrusis,
        composed_on=composed_on, composer=composer,
    )
    config = config_for(scoring)
    if brief.engrave_solo:
        # A solo melodic instrument engraves on ONE staff regardless of the
        # instrument set (the violin_duo shares one body, so config_for would
        # otherwise brace it as a keyboard grand staff). NOTATION ONLY: the
        # 2-voice stream and audio are untouched. LayoutConfig's non-policy
        # fields keep config_for's defaults (config_for sets policy alone).
        config = LayoutConfig(policy=NOTATION_POLICY_SINGLE_STAFF)
    # The texture presets' voices take their home staff from the plan (S1.0 C20); every other genre's from
    # its realised median, as before.
    layout = resolve_layout(notes=stream, header=header, config=config,
                            planned_homes=planned_homes(plan=plan, brief=brief, scoring=scoring, config=config))
    check_layout(notes=stream, tags=layout.tags, header=header, config=config)
    return LaidScore(stream=stream, header=header, config=config, tags=layout.tags, homes=layout.homes)


def engrave_score(
    *,
    notes: list[Note],
    grid: HarmonicGrid,
    brief: ResolvedBrief,
    scoring: Scoring,
    total_bars: int,
    tempo_bpm: int,
    out_stem: Path,
    span_marks: tuple[int, ...] = (),
    anacrusis: Fraction = Fraction(0),
    extended: bool = False,
    composer: str | None = None,
    composed_on: str | None = None,
    plan: FormalPlan | None = None,
    scores: PieceScores | None = None,
    annotate_lilypond: bool = False,
    annotate_musicxml: bool = False,
    gen_commit: str | None = None,
    lilypond_midi: bool = False,
) -> tuple[Path, Path]:
    """Emit `<out_stem>.mxl` (compressed MusicXML) and `<out_stem>.ly`; returns both paths.

    `composer`/`composed_on` override the credit and date printed in the
    header. Both None reproduce the corpus default (`NOTATION_COMPOSER` +
    today's `yy/mm/dd`); the publisher passes "Serenda" and a Roman-month
    date. The date stays formatted at this IO edge so the core is pure (A008).

    Annotation (annotation.md) is OFF by default. `annotate_lilypond` overlays the analysis in the
    `.ly`/PDF; `annotate_musicxml` overlays it in the `.mxl` as `<direction>` marks (the tonal
    journey + boundary marks + the harmonic grid's roman numerals) so a MuseScore import carries the
    analysis for AUDITIONING (operator ruling 2026-08-24, reversing the 2026-07-09 clean-`.mxl`
    policy now that the sink is `<direction>`, not the import-breaking `<lyric>`). Either flag needs
    `plan` and `scores` (the annotation is a pure function of them, S3); it is validated against the
    notes before write (S9). A re-barred score (`engrave_metre`) stays clean urtext on both backends
    (the compose-bar marks cannot be re-barred). A texture preset needs `plan` too: its voices' home
    staves are planned (`staff_home_planned`, S1.0 C20). `lilypond_midi` adds a `\\midi` block to the
    `.ly` (the publisher's score video needs LilyPond's MIDI of the engraving; the PDF never does)."""
    when: str = composed_on if composed_on is not None else date.today().strftime("%y/%m/%d")
    laid: LaidScore = laid_score(notes=notes, grid=grid, brief=brief, scoring=scoring, total_bars=total_bars,
                                 tempo_bpm=tempo_bpm, span_marks=span_marks, anacrusis=anacrusis,
                                 composed_on=when, composer=composer, plan=plan)
    stream, header, config, tags = laid.stream, laid.header, laid.config, laid.tags
    annotation: Annotation | None = None
    # A re-barred score (engrave_metre) is clean urtext on BOTH backends: the annotation spans/marks
    # are COMPOSE-bar-indexed and would land on the wrong bars once the score is re-barred onto the
    # finer engraved metre, so the analysis overlay is not a capability of a re-barred score (the
    # .mxl is likewise always clean urtext). Suppress it here rather than engrave misplaced marks.
    if (annotate_lilypond or annotate_musicxml) and brief.engrave_metre is not None:
        _LOG.warning(
            "annotation suppressed: genre %s engraves in %s (engrave_metre re-bar); the compose-bar "
            "annotation overlay cannot be re-barred, so both backends stay clean urtext",
            brief.genre, brief.engrave_metre,
        )
        annotate_lilypond = False
        annotate_musicxml = False
    if annotate_lilypond or annotate_musicxml:
        assert plan is not None and scores is not None, (
            "annotation needs the FormalPlan and the PieceScores (annotation.md "
            "S3); pass plan= and scores= or turn every annotation toggle off"
        )
        annotation = build_annotation(
            plan=plan, brief=brief, scores=scores, notes=notes, tempo_bpm=tempo_bpm,
            span_marks=span_marks, formation=scoring.formation,
            provenance=Provenance(
                seed=brief.seed,
                gen_commit=gen_commit if gen_commit is not None else _gen_commit(),
                brief_hash=brief_hash(brief), date=when,
            ),
        )
        assert_annotation_valid(annotation=annotation, plan=plan, brief=brief)
        _write_artefact_sheet(
            annotation=annotation, out_stem=out_stem, metre=brief.metre,
            total_bars=total_bars, anacrusis=anacrusis,
        )
    mxl_path: Path = out_stem.with_suffix(".mxl")
    lilypond_path: Path = out_stem.with_suffix(".ly")
    write_musicxml(
        notes=stream, tags=tags, header=header, config=config,
        path=mxl_path, extended=extended, homes=laid.homes,
        annotation=annotation if annotate_musicxml else None,
    )
    write_lilypond(
        notes=stream, tags=tags, header=header, config=config,
        path=lilypond_path, homes=laid.homes,
        annotation=annotation if annotate_lilypond else None, midi=lilypond_midi,
    )
    return mxl_path, lilypond_path
