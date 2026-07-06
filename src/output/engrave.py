"""The notation subsystem's one entry point (notation_output.md S2.1).

composed score -> build_score_source -> resolve_layout (once) -> both
backends. The resolver runs ONCE; the writers consume the identical stream
and differ only in serialisation. check_layout gates every engraving --
a malformed layout never reaches a file.
"""

from datetime import date
from fractions import Fraction
from pathlib import Path

from common.domain import HarmonicGrid, Note, ResolvedBrief, Scoring
from output.layout_check import check_layout
from output.lilypond_writer import write_lilypond
from output.musicxml_writer import write_musicxml
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout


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
) -> tuple[Path, Path]:
    """Emit `<out_stem>.musicxml` and `<out_stem>.ly`; returns both paths.

    `composer`/`composed_on` override the credit and date printed in the
    header. Both None reproduce the corpus default (`NOTATION_COMPOSER` +
    today's `yy/mm/dd`); the publisher passes "Serenda" and a Roman-month
    date. The date stays formatted at this IO edge so the core is pure (A008).
    """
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
    musicxml_path: Path = out_stem.with_suffix(".musicxml")
    lilypond_path: Path = out_stem.with_suffix(".ly")
    write_musicxml(
        notes=stream, tags=tags, header=header, config=config,
        path=musicxml_path, extended=extended,
    )
    write_lilypond(
        notes=stream, tags=tags, header=header, config=config,
        path=lilypond_path,
    )
    return musicxml_path, lilypond_path
