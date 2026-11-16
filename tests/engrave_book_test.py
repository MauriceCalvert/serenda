"""A multi-movement work engraved as ONE book (`output.engrave_book`, `lilypond_writer.write_lilypond_book`): each
movement keeps its own score -- its key, its tempo, its heading -- under the work's one title, and writes its own
MusicXML. Must-reject first (E007): an empty book, a heading or a title holding a quote (it would end the LilyPond
string). The book compiles where LilyPond is installed, so a spliced score that LilyPond refuses is caught here."""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
from output.engrave_book import BookMovement, engrave_book, work_instruments, write_lilypond_book
from output.ly_score_frame import book_preamble
from output.pdf_compile import compile_pdf, lilypond_path
from tests.formed_scoring import formed

_f = Fraction


def _movement(heading: str, *, key: str, tempo: int, base: int) -> BookMovement:
    notes = [a_note(pitch=base + [0, 2, 4, 5][k % 4], onset=_f(k, 4), duration=_f(1, 4), voice=0, degree=1 + k % 4,
                    local_key=key) for k in range(8)] + [
        a_note(pitch=base - 24, onset=_f(k, 2), duration=_f(1, 2), voice=1, degree=1, local_key=key) for k in range(4)]
    return BookMovement(heading=heading, notes=notes,
                        grid=a_grid(slots=(a_slot(start=_f(0), end=_f(64), local_key=key),)),
                        brief=dataclasses.replace(a_brief(home_key=key), home_key=key),
                        scoring=formed(a_scoring(), formation="keyboard_2"), total_bars=2, tempo_bpm=tempo, plan=None)


def _book(tmp_path: Path) -> tuple[tuple[Path, ...], Path]:
    return engrave_book(movements=(_movement("Capriccio", key="C", tempo=96, base=72),
                                   _movement("Fugue", key="C", tempo=72, base=60)),
                        out_stem=tmp_path / "work", title="Capriccio and Fugue", composer="Serenda",
                        composed_on="16 XI 2026")


def check_an_empty_book_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no movements"):
        engrave_book(movements=(), out_stem=tmp_path / "w", title="T", composer="S", composed_on="d")
    with pytest.raises(AssertionError, match="no scores"):
        write_lilypond_book(path=tmp_path / "w.ly", preamble=[], scores=[])


def check_movements_in_two_home_keys_are_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="share its home key"):
        engrave_book(movements=(_movement("Capriccio", key="C", tempo=96, base=72),
                                _movement("Fugue", key="G", tempo=72, base=67)),
                     out_stem=tmp_path / "w", title="T", composer="S", composed_on="d")


def check_the_instrument_line_names_instruments_never_a_parts_actuator() -> None:
    """The capriccio's two hands and the woven fugue's three players all play the one harpsichord: one instrument.
    REJECT half: a second instrument file in the work is named, in order of appearance."""
    woven = a_scoring(assignments={v: a_instrument(name=f"harpsichord_p{v}", body=f"player_{v}", stem="harpsichord")
                                   for v in range(3)})
    capriccio = _movement("Capriccio", key="C", tempo=96, base=72)
    fugue = dataclasses.replace(capriccio, heading="Fugue", scoring=woven)
    assert work_instruments((capriccio, fugue)) == "Harpsichord"
    flute = a_scoring(assignments={0: a_instrument(name="breath", body="player_0", stem="flute_concert")})
    assert work_instruments((fugue, dataclasses.replace(capriccio, scoring=flute))) == "Harpsichord, Flute_Concert"


def check_a_quote_in_a_heading_or_title_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="quote"):
        book_preamble(title='The "Great"', composer="S", instrument="Harpsichord")
    with pytest.raises(AssertionError, match="quote"):
        engrave_book(movements=(_movement('Fugue "I"', key="C", tempo=96, base=72),), out_stem=tmp_path / "w",
                     title="T", composer="S", composed_on="d")


def check_each_movement_keeps_its_own_score_under_one_title(tmp_path: Path) -> None:
    mxls, ly = _book(tmp_path)
    text: str = ly.read_text(encoding="utf-8")
    assert [p.name for p in mxls] == ["work.m1.mxl", "work.m2.mxl"] and all(p.is_file() for p in mxls)
    assert text.count("\\version") == 1 and text.count('title = "Capriccio and Fugue in C"') == 1
    assert text.count("\\score {") == 2 and text.count("global = {") == 2
    first, second = text.index('piece = "Capriccio"'), text.index('piece = "Fugue"')
    assert text.index("global = {") < first < text.rindex("global = {") < second     # each score its own spine
    assert text.count("\\key c \\major") == 2
    assert text.index("= 96") < first < text.index("= 72") < second                   # each its own tempo


@pytest.mark.skipif(lilypond_path() is None, reason="LilyPond is not installed")
def check_the_book_compiles(tmp_path: Path) -> None:
    _mxls, ly = _book(tmp_path)
    assert compile_pdf(ly_path=ly, out_pdf=tmp_path / "work.pdf").stat().st_size > 0
