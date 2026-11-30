"""Publish one MULTI-MOVEMENT work -- a capriccio with its fugue inside (toccata.md S6o.1) -- as a bundle under
``publish/NNN_Title_Key_Mode/``, by the publish procedure a single piece takes (``publisher.publish``).

The work is composed and joined by its tool (``tools/capriccio_fugue.py --publish``), which gates the joined
``.note`` on the checker before anything here runs (E010). The tool stages the joined work's files under one name:
``.note``, ``.mid``, ``.human.mid``, ``.formation``, ``.trace``, and the work's ``.brief``, the inputs that recompose
it. This module adds what publishing adds:
- the FLAC, rendered through the work's consort (Werckmeister III / A4=415, with reverb) and tagged;
- the engraved BOOK (``output.engrave_book``): one PDF of the movements in order, each under its heading, and one
  MusicXML a movement (``.m1.mxl`` ...).
It encodes an MP3 from the tagged FLAC. It then moves the deliverables into the bundle (``publish.rehome``'s allow-list). Every artifact is built in staging
first, so a failure leaves no half-written bundle. The movements must have composed at the publish humanisation
(0.4): the work's ``.human.mid`` was joined from theirs, so a movement humanised otherwise refuses the publish.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from driver import ComposeResult
from output.engrave_book import BookMovement, engrave_book
from output.pdf_compile import compile_pdf
from publisher import flac_tags, naming, render
from publisher._paths import PUBLISH_DIR
from publisher.render_progress import RenderStage
from publisher.publish_mp3 import encode_mp3
from publisher.publish import PUBLISH_COMPOSER, PUBLISH_HUMANISATION, allocate_bundle, rehome

_logger: logging.Logger = logging.getLogger("publisher")
_STAGED: tuple[str, ...] = (".note", ".mid", ".human.mid", ".formation", ".trace", ".brief")   # the tool's files


@dataclass(frozen=True)
class WorkMovement:
    """One movement of a work: its engraved heading and its compose."""

    heading: str
    result: ComposeResult


def _book_movement(m: WorkMovement) -> BookMovement:
    r: ComposeResult = m.result
    assert r.brief is not None and r.scoring is not None and r.tempo is not None and r.plan is not None, (
        f"movement {m.heading!r}: engraving needs a ComposeResult carrying brief/scoring/tempo/plan; compose() "
        f"populates them")
    assert r.brief.humanisation_intensity == PUBLISH_HUMANISATION, (
        f"movement {m.heading!r} ({r.brief.genre}) composed at humanisation {r.brief.humanisation_intensity}, not "
        f"the publish condition {PUBLISH_HUMANISATION}: the work's .human.mid joins the movements' own, so set the "
        f"genre's humanisation_intensity to {PUBLISH_HUMANISATION} or compose the work without --publish")
    return BookMovement(heading=m.heading, notes=r.notes, grid=r.plan.harmonic_grid, brief=r.brief,
                        scoring=r.scoring, total_bars=r.plan.total_bars, tempo_bpm=r.tempo, plan=r.plan)


def publish_work(*, staging: Path, work_name: str, movements: tuple[WorkMovement, ...], title: str, home_key: str,
                 consort: str, consort_layout: str | None = None, index: int | None = None, publish_dir: Path = PUBLISH_DIR,
                 when: date | None = None, video: bool = False, gap_seconds: float = 0.0,
                 on_stage: Callable[[RenderStage], None] | None = None) -> Path:
    """Render, tag and engrave the work staged as ``staging/<work_name>.*`` (module docstring), then bundle it;
    returns the bundle folder. *title* names the work (underscores read as spaces, ``naming.piece_title``)."""
    staged: Path = staging / work_name
    missing: list[str] = [s for s in _STAGED if not Path(f"{staged}{s}").is_file()]
    assert not missing, f"{staging}: the work {work_name} staged no {missing}; the tool writes every one"
    book: tuple[BookMovement, ...] = tuple(_book_movement(m) for m in movements)
    mode: str = "minor" if home_key.endswith("m") else "major"
    published_on: date = when if when is not None else date.today()
    flac: Path = Path(f"{staged}.flac")
    render.render_flac(human_mid=Path(f"{staged}.human.mid"), out_flac=flac, consort=consort, consort_layout=consort_layout, reverb=True)
    flac_tags.write_vorbis_comments(flac, {
        "TITLE": naming.piece_title(genre=title, home_key=home_key, mode=mode, title=title),
        "COMPOSER": PUBLISH_COMPOSER, "ARTIST": PUBLISH_COMPOSER,
        "GENRE": book[0].brief.genre.capitalize(), "DATE": published_on.strftime("%Y/%m/%d"),
    })
    if on_stage is not None:
        on_stage("engraving")
    _mxls, ly = engrave_book(movements=book, out_stem=staged, title=title.replace("_", " "),
                             composer=PUBLISH_COMPOSER, composed_on=naming.roman_date(published_on), home_key=home_key)
    compile_pdf(ly_path=ly, out_pdf=Path(f"{staged}.pdf"))
    if video:
        if on_stage is not None:
            on_stage("video")
        from publisher.work_video import render_work_video
        render_work_video(results=tuple(m.result for m in movements), flac=flac, out=Path(f"{staged}.mp4"),
                          composer=PUBLISH_COMPOSER, composed_on=naming.roman_date(published_on), gap_seconds=gap_seconds)
    if on_stage is not None:
        on_stage("bundling")
    encode_mp3(flac)
    _idx, bundle = allocate_bundle(lambda idx: naming.piece_stem(index=idx, genre=title, home_key=home_key,
                                                                 mode=mode, consort=consort, title=title), publish_dir, index=index)
    rehome(staging, bundle, work_name, bundle.name)
    _logger.info("published %s: %d movements", bundle.name, len(book))
    return bundle
