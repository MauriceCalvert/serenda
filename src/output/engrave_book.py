"""Engrave a MULTI-MOVEMENT work (a capriccio with its fugue inside, toccata.md S6o.1) as one book.

Each movement keeps its own composed score: its notes, harmonic grid, brief, scoring, bar count and tempo, laid out
ONCE by ``engrave.laid_score`` exactly as a single piece is. A movement does not borrow another's layout, spelling or
tempo. The LilyPond backend writes them in order into ONE ``.ly`` (``write_lilypond_book``) under the
work's title, each score with its movement heading. MusicXML holds one score a file, so each movement writes its
own ``<stem>.m<k>.mxl`` (1-based), clean urtext. Annotation is never engraved here: a published work is urtext.
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.domain import FormalPlan, HarmonicGrid, Note, ResolvedBrief, Scoring
from output.engrave import LaidScore, laid_score
from output.lilypond_writer import score_lines
from output.ly_score_frame import book_preamble
from output.musicxml_writer import write_musicxml

MOVEMENT_MXL: str = ".m{k}.mxl"     # a movement's MusicXML suffix, k 1-based (publisher.publish's bundle allow-list)


@dataclass(frozen=True)
class BookMovement:
    """One movement of a book: its heading and its composed score (``driver.ComposeResult``'s fields)."""

    heading: str
    notes: list[Note]
    grid: HarmonicGrid
    brief: ResolvedBrief
    scoring: Scoring
    total_bars: int
    tempo_bpm: int
    plan: FormalPlan | None   # the texture presets read their planned staff homes off it (engrave.laid_score)


def work_instruments(movements: tuple[BookMovement, ...]) -> str:
    """The book's instrument line: the distinct INSTRUMENTS the movements are scored for (each part's instrument
    file, ``Instrument.stem``), in order of appearance. A woven fugue's three players on the one harpsichord are one
    instrument, as the capriccio's two hands are, so the line reads "Harpsichord" -- never a part's actuator name."""
    stems: list[str] = [inst.stem for m in movements for _v, inst in sorted(m.scoring.assignments.items())]
    return ", ".join(stem.title() for stem in dict.fromkeys(stems))


def write_lilypond_book(*, path: Path, preamble: list[str], scores: list[list[str]]) -> None:
    """Emit ONE ``.ly`` holding several scores in order under the work's *preamble*
    (``ly_score_frame.book_preamble``), each score as ``lilypond_writer.score_lines`` writes it with its movement
    heading. Each score redefines ``\\global`` just before it, so each keeps its own key, metre and tempo."""
    assert path.parent.exists(), f"output directory {path.parent} does not exist"
    assert scores, "a book of no scores"
    lines: list[str] = list(preamble)
    for score in scores:
        lines.extend(score + [""])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def engrave_book(*, movements: tuple[BookMovement, ...], out_stem: Path, title: str, composer: str,
                 composed_on: str, home_key: str | None = None) -> tuple[tuple[Path, ...], Path]:
    """Write ``<out_stem>.m<k>.mxl`` for each movement and ``<out_stem>.ly`` holding them all (module docstring);
    returns the MusicXML paths in movement order and the ``.ly``. *composer* and *composed_on* make the credit, as
    for a single piece (``engrave.engrave_score``)."""
    assert movements, "a book of no movements"
    laid: list[LaidScore] = [laid_score(notes=m.notes, grid=m.grid, brief=m.brief, scoring=m.scoring,
                                        total_bars=m.total_bars, tempo_bpm=m.tempo_bpm, span_marks=(),
                                        anacrusis=Fraction(0), composed_on=composed_on, composer=composer, plan=m.plan)
                             for m in movements]
    mxls: list[Path] = []
    for k, score in enumerate(laid, start=1):
        mxl: Path = out_stem.with_name(out_stem.name + MOVEMENT_MXL.format(k=k))
        write_musicxml(notes=score.stream, tags=score.tags, header=score.header, config=score.config, path=mxl,
                       homes=score.homes)
        mxls.append(mxl)
    if home_key is None:
        home_key = movements[0].brief.home_key
        assert all(m.brief.home_key == home_key for m in movements), "Specify a work key if its movements do not share its home key."
    ly: Path = out_stem.with_suffix(".ly")
    write_lilypond_book(
        path=ly, preamble=book_preamble(title=f"{title} in {home_key}", composer=laid[0].header.composer,
                                        instrument=work_instruments(movements)),
        scores=[score_lines(notes=score.stream, tags=score.tags, header=score.header, config=score.config,
                            homes=score.homes, piece=m.heading) for m, score in zip(movements, laid)])
    return tuple(mxls), ly
