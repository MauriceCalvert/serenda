"""The notation subsystem's one entry point (notation_output.md S2.1).

composed score -> build_score_source -> resolve_layout (once) -> both
backends. The resolver runs ONCE; the writers consume the identical stream
and differ only in serialisation. check_layout gates every engraving --
a malformed layout never reaches a file.
"""

import shutil
import subprocess
from datetime import date
from fractions import Fraction
from pathlib import Path

from annotation.build import build_annotation
from annotation.model import Annotation
from annotation.provenance import Provenance, brief_hash
from annotation.render import timeline_text
from annotation.validate import assert_annotation_valid
from common.domain import FormalPlan, HarmonicGrid, Note, ResolvedBrief, Scoring
from output.layout_check import check_layout
from output.lilypond_writer import write_lilypond
from output.musicxml_writer import write_musicxml
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout
from scorer.evaluation_scorer import PieceScores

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


def engrave_score(
    *,
    notes: list[Note],
    grid: HarmonicGrid,
    brief: ResolvedBrief,
    scoring: Scoring,
    total_bars: int,
    tempo_bpm: int,
    out_stem: Path,
    section_marks: tuple[int, ...] = (),
    anacrusis: Fraction = Fraction(0),
    extended: bool = False,
    composer: str | None = None,
    composed_on: str | None = None,
    plan: FormalPlan | None = None,
    scores: PieceScores | None = None,
    annotate_lilypond: bool = False,
    timeline: bool = False,
    gen_commit: str | None = None,
) -> tuple[Path, Path]:
    """Emit `<out_stem>.mxl` (compressed MusicXML) and `<out_stem>.ly`; returns both paths.

    `composer`/`composed_on` override the credit and date printed in the
    header. Both None reproduce the corpus default (`NOTATION_COMPOSER` +
    today's `yy/mm/dd`); the publisher passes "Serenda" and a Roman-month
    date. The date stays formatted at this IO edge so the core is pure (A008).

    The `.mxl` is ALWAYS the clean urtext score: annotations engrave to the
    LilyPond `.ly` only, so the MusicXML MuseScore imports carries no marks or
    analysis lyrics that would break the import (operator 2026-07-09).
    Annotation (annotation.md) is OFF by default: `annotate_lilypond` writes the
    plan header + boundary marks into the `.ly`; `timeline` writes the
    operator-facing `<out_stem>.timeline.txt`. Either requires `plan` and
    `scores` (the annotation is a pure function of them, S3); the annotation is
    validated against the notes before write (S9)."""
    when: str = composed_on if composed_on is not None else date.today().strftime("%y/%m/%d")
    stream, header = build_score_source(
        notes=notes, grid=grid, brief=brief, scoring=scoring,
        total_bars=total_bars, tempo_bpm=tempo_bpm,
        section_marks=section_marks, anacrusis=anacrusis,
        composed_on=when, composer=composer,
    )
    config = config_for(scoring)
    tags = resolve_layout(notes=stream, header=header, config=config)
    check_layout(notes=stream, tags=tags, header=header, config=config)
    annotation: Annotation | None = None
    if annotate_lilypond or timeline:
        assert plan is not None and scores is not None, (
            "annotation needs the FormalPlan and the PieceScores (annotation.md "
            "S3); pass plan= and scores= or turn every annotation toggle off"
        )
        annotation = build_annotation(
            plan=plan, brief=brief, scores=scores, notes=notes, tempo_bpm=tempo_bpm,
            section_marks=section_marks,
            provenance=Provenance(
                seed=brief.seed,
                gen_commit=gen_commit if gen_commit is not None else _gen_commit(),
                brief_hash=brief_hash(brief), date=when,
            ),
        )
        assert_annotation_valid(annotation=annotation, plan=plan, brief=brief)
    mxl_path: Path = out_stem.with_suffix(".mxl")
    lilypond_path: Path = out_stem.with_suffix(".ly")
    write_musicxml(
        notes=stream, tags=tags, header=header, config=config,
        path=mxl_path, extended=extended,
    )
    write_lilypond(
        notes=stream, tags=tags, header=header, config=config,
        path=lilypond_path,
        annotation=annotation if annotate_lilypond else None,
    )
    if timeline and annotation is not None:
        timeline_path: Path = out_stem.parent / f"{out_stem.name}.timeline.txt"
        timeline_path.write_text(timeline_text(annotation), encoding="utf-8")
    return mxl_path, lilypond_path
