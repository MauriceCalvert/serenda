"""Octave-displaced preferred readings are SURFACED, by name (#0243).

Selection ranks on grid provenance, repair, metre and title; nothing in it looks at
register, so two transcriptions of one piece an octave apart are indistinguishable to it.
BWV 847's preferred reading opens C6 where the operator identified C5 by ear.

The detector reports rather than fails, because several of the pairs it finds are a
legitimate organ 8'-versus-4' transcription and only the ear separates those from BWV 847.

Method note this file exists to enforce (E007): the first detector written for this
returned 0, because it required the two readings to hold the same note COUNT -- which
excludes BWV 847 itself (1,090 against 1,094), the one case proven by hand. The positive
control is therefore a check here, not a remark.

Pure over the comparison; the DB-backed check skips in a worktree with no corpus.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_register import (OPENING_NOTES, displaced_readings,
                                                     octave_offset)

_BWV847_PREFERRED = (84, 75, 74, 75, 72, 75, 74, 75)     # C6 Eb5 D5 Eb5 C5 Eb5 D5 Eb5
_BWV847_REJECTED = (72, 63, 62, 63, 60, 63, 62, 63)      # the same figure an octave down


def check_the_known_positive_control_is_detected() -> None:
    """BWV 847, the case proven by hand. A sweep that has never returned its own positive
    control proves nothing, so this is the first check in the file."""
    assert octave_offset(preferred=_BWV847_PREFERRED, other=_BWV847_REJECTED) == 12


def check_a_two_octave_displacement_is_detected() -> None:
    """Four of the ten sit at -24; a rule keyed on 12 alone would miss them."""
    lower = tuple(p - 24 for p in _BWV847_PREFERRED)
    assert octave_offset(preferred=_BWV847_PREFERRED, other=lower) == 24


def check_two_readings_at_the_same_pitch_are_not_flagged() -> None:
    assert octave_offset(preferred=_BWV847_PREFERRED,
                         other=_BWV847_PREFERRED) is None


def check_a_non_octave_transposition_is_not_flagged() -> None:
    """A different KEY is not a displaced transcription of the same reading."""
    fifth = tuple(p + 7 for p in _BWV847_PREFERRED)
    assert octave_offset(preferred=_BWV847_PREFERRED, other=fifth) is None


def check_an_inconstant_offset_is_not_flagged() -> None:
    """REJECT FIXTURE. Two readings that merely DIFFER -- one note displaced, an ornament,
    a different edition -- are ordinary and must not reach the adjudication list."""
    one_note = list(_BWV847_REJECTED)
    one_note[3] += 12
    assert octave_offset(preferred=_BWV847_PREFERRED,
                         other=tuple(one_note)) is None


def check_a_short_opening_is_not_flagged() -> None:
    """Fewer notes than the prefix cannot establish a constant offset, and guessing from
    two would flag every pair that happens to open an octave apart."""
    assert octave_offset(preferred=_BWV847_PREFERRED[:2],
                         other=_BWV847_REJECTED[:2]) is None
    assert OPENING_NOTES == 8


def _clone_row(conn: sqlite3.Connection, *, table: str, source_id: int,
               **overrides) -> None:
    """Copy one row, applying overrides. Column list read from the schema, so a new column
    cannot silently drop out of the clone."""
    columns = [r[1] for r in conn.execute(f"PRAGMA table_info({table})")]
    conn.row_factory = sqlite3.Row
    row = dict(conn.execute(
        f"SELECT * FROM {table} WHERE ID = ?", (source_id,)).fetchone())
    row.update(overrides)
    conn.execute(f"INSERT INTO {table} ({','.join(columns)}) VALUES "
                 f"({','.join('?' * len(columns))})", [row[c] for c in columns])


def _sibling_reading(conn: sqlite3.Connection, *, transpose: int) -> None:
    """A SECOND reading of the same (work, ordinal): the loaded movement cloned, its notes
    shifted by `transpose`, and marked NOT preferred. That is the shape the detector exists
    to compare -- one file per work cannot produce it."""
    file_id, movement, actuator = 900, 900, 900
    _clone_row(conn, table="tFile", source_id=1, ID=file_id, path="alt.mid")
    _clone_row(conn, table="tMovement", source_id=1, ID=movement, file=file_id,
               preferred=0, preference_reason=None)
    _clone_row(conn, table="tActuator", source_id=1, ID=actuator, movement=movement)
    for offset, note in enumerate(conn.execute(
            "SELECT ID FROM tNote WHERE actuator = 1 ORDER BY ID").fetchall()):
        _clone_row(conn, table="tNote", source_id=int(note[0]),
                   ID=900 + offset, actuator=actuator)
    conn.execute("UPDATE tNote SET midiNote = midiNote + ? WHERE actuator = ?",
                 (transpose, actuator))


def _two_readings(tmp_path, *, transpose: int) -> sqlite3.Connection:
    import mido

    from canonical_fixture import load_path, make_file, off, on
    pitches = [72, 63, 62, 63, 60, 63, 62, 63, 72, 63]     # BWV 847's opening figure
    events: list = [mido.MetaMessage("time_signature", numerator=4, denominator=4)]
    for pitch in pitches:
        events += [on(pitch), off(pitch, t=240)]
    conn = load_path(make_file(str(tmp_path / "src.mid"), tracks=[events]))
    conn.execute("UPDATE tMovement SET preferred = 1, preference_reason = 'only_file'")
    _sibling_reading(conn, transpose=transpose)
    return conn


def check_the_detector_names_the_movements_it_flags(tmp_path) -> None:
    """End to end over the real schema: the report must NAME the pair and the interval,
    because a count says "there are 10" and leaves nobody able to act on it."""
    lines = displaced_readings(_two_readings(tmp_path, transpose=-12))
    assert len(lines) == 1, lines
    assert "movement 1" in lines[0] and "movement 900" in lines[0], lines[0]
    assert "+12 semitones" in lines[0], lines[0]


def check_a_sibling_at_the_same_register_is_not_named(tmp_path) -> None:
    """REJECT FIXTURE for the sweep itself: two readings of one movement are ORDINARY, and
    a detector that named them would put every competition set on the adjudication list."""
    assert displaced_readings(_two_readings(tmp_path, transpose=0)) == []
