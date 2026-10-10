"""output.note_lines: the `<stem>.lines` sidecar that names a same-track chord's line note where it is not the group's
lowest (G3d design S7.1, S9 row `.lines`).

Falsifiers first (E007): a sidecar row in no group, two named rows in one group, a row matching no note of its
`.note`, a wrong header and a doubled row are each refused. Accept: writing the `.note` and the sidecar and reading
them back reproduces every note's (pitch, onset, duration, voice, grip); the sidecar's offsets are the `.note`'s rows
character for character; a piece whose every chord reads its lowest writes no file (and clears a stale one); a group
nothing names re-reads with its lowest as the line. Every fixture is authored here (E008)."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest

from common.domain import Note
from common.note_event import NoteEvent
from exordium.exordium_writer import NOTE_WRITER
from output.note_lines import mark_lines, write_lines
from theory.voice_line import voice_lines
from tools import check_piece_cli

_METRE: tuple[int, int] = (3, 8)
_E: Fraction = Fraction(1, 8)


def _n(pitch: int, onset: Fraction, voice: int, *, grip: bool = False, dur: Fraction = _E) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1, grip=grip)


def gripping_piece() -> list[Note]:
    """Bar 1: RH top-line thirds G5/E5 A5/F5 B5/G5 (grip tones BELOW, marked) over an LH bass C3 D3 E3 with octave grips
    above (marked); bar 2: a plain RH C6 over a plain LH C3 (a 16th) then D3. The RH line is the top; the parallel
    twelfths G5/C3 A5/D3 B5/E3 lie between the LINES, the grip tones make none with the bass."""
    rh: list[Note] = [_n(top, i * _E, 0) for i, top in enumerate((79, 81, 83))]
    rh += [_n(low, i * _E, 0, grip=True) for i, low in enumerate((76, 77, 79))]
    lh: list[Note] = [_n(bass, i * _E, 1) for i, bass in enumerate((48, 50, 52))]
    lh += [_n(bass + 12, i * _E, 1, grip=True) for i, bass in enumerate((48, 50, 52))]
    bar2: list[Note] = [_n(84, Fraction(3, 8), 0, dur=Fraction(3, 8)), _n(48, Fraction(3, 8), 1, dur=Fraction(1, 16)),
                        _n(50, Fraction(7, 16), 1, dur=Fraction(5, 16))]
    return sorted(rh + lh + bar2, key=lambda n: (n.onset, n.voice, n.pitch))


def write_piece(notes: list[Note], folder: Path, stem: str = "p") -> Path:
    """The `.note` by the real writer (the driver's own events) and the sidecar by `write_lines`; the `.note` path."""
    folder.mkdir(parents=True, exist_ok=True)
    note: Path = folder / f"{stem}.note"
    NOTE_WRITER.write_note(events=[NoteEvent(onset=n.onset, duration=n.duration, pitch=n.pitch, channel=n.voice,
                                             velocity=64) for n in notes], metre=_METRE, path=note)
    write_lines(notes=notes, path=note.with_suffix(".lines"))
    return note


def _facts(notes: list[Note]) -> list[tuple[int, Fraction, Fraction, int, bool]]:
    return sorted((n.pitch, Fraction(n.onset), Fraction(n.duration), n.voice, n.grip) for n in notes)


def check_write_then_read_reproduces_every_note_and_its_mark(tmp_path: Path) -> None:
    notes: list[Note] = gripping_piece()
    reread: list[Note] = check_piece_cli.load_note_csv(path=write_piece(notes, tmp_path))
    assert _facts(reread) == _facts(notes)
    assert [n.pitch for n in voice_lines(notes=reread)[0]] == [79, 81, 83, 84]       # the RH top is the line


def check_the_sidecar_names_only_lines_above_their_group_by_the_note_rows_own_offsets(tmp_path: Path) -> None:
    note: Path = write_piece(gripping_piece(), tmp_path)
    rows: list[str] = note.with_suffix(".lines").read_text(encoding="ascii").splitlines()
    assert rows == ["offset,track,midi", "0,0,79", "0.125,0,81", "0.25,0,83"]   # the LH bass is its lowest: unnamed
    note_offsets: set[str] = {line.split(",")[0] for line in note.read_text(encoding="ascii").splitlines()[1:]}
    assert {r.split(",")[0] for r in rows[1:]} <= note_offsets


def check_a_piece_whose_every_line_is_lowest_writes_no_sidecar_and_clears_a_stale_one(tmp_path: Path) -> None:
    """The LH grips and an UNMARKED legacy group (Device D's double, a sequence stack) read their lowest: no file."""
    notes: list[Note] = [n for n in gripping_piece() if n.voice == 1] + [_n(72, Fraction(0), 0), _n(76, Fraction(0), 0)]
    stale: Path = tmp_path / "p.lines"
    stale.write_text("offset,track,midi\n0,0,79", encoding="ascii")
    assert write_lines(notes=notes, path=stale) is None
    assert not stale.exists()
    assert write_lines(notes=[_n(72, Fraction(0), 0)], path=stale) is None and not stale.exists()


def check_a_group_nothing_names_reads_its_lowest_as_the_line(tmp_path: Path) -> None:
    notes: list[Note] = [_n(72, Fraction(0), 0), _n(76, Fraction(0), 0), _n(79, _E, 0)]
    marked: list[Note] = mark_lines(notes=notes, lines_path=tmp_path / "absent.lines")
    assert [(n.pitch, n.grip) for n in marked] == [(72, False), (76, True), (79, False)]
    assert voice_lines(notes=marked) == voice_lines(notes=notes)


@pytest.mark.parametrize("sidecar, match", [
    ("offset,track,midi\n0.125,0,81", "in no group"),                    # a named note that sounds alone
    ("offset,track,midi\n0,0,79\n0,0,76", "two rows named"),             # two lines in one group
    ("offset,track,midi\n0,0,80", "matches no row"),                     # a pitch the group does not hold
    ("offset,track,midi\n0.0625,0,79", "matches no row"),                # an offset no row has
    ("offset,voice,midi\n0,0,79", "columns"),                            # the wrong header
    ("offset,track,midi\n0,0,79\n0,0,79", "listed twice"),               # a doubled row
])
def check_a_malformed_or_foreign_sidecar_is_refused(tmp_path: Path, sidecar: str, match: str) -> None:
    """MUST-REJECT: each way a sidecar can disagree with its `.note`."""
    notes: list[Note] = [_n(79, Fraction(0), 0), _n(76, Fraction(0), 0), _n(81, _E, 0)]
    path: Path = tmp_path / "p.lines"
    path.write_text(sidecar, encoding="ascii")
    with pytest.raises(AssertionError, match=match):
        mark_lines(notes=notes, lines_path=path)
