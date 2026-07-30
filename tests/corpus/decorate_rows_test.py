"""Falsifiable checks for the decoration read edge (E007, spec S4a + S13).

Two properties, each with reject fixtures:

  * the read unit is the `(track, channel)` STREAM and junk is excluded -- a decorator
    that grouped by voice would silently group wrongly, because there is no voice column
    left to group by;
  * `melodic_doubt` fires on BOTH ways a stream's "next note" fails to be a melodic
    successor (chord partner, overrunning gate) and stays quiet otherwise. A flag that
    only ever fires, or never fires, would satisfy a consumer while telling it nothing.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from corpus.tools.canonical.decorate_rows import (DecoRow, by_stream, load_movement_notes,
                                                  melodic_doubt)

# (id, track, channel, midi, onset_tick, release_tick, rawOffset, Duration, durationDoubt)
_NOTES = (
    (1, 10, 0, 60, 0,   48,  0.00, 0.25, 0),
    (2, 10, 0, 64, 48,  96,  0.25, 0.25, 0),
    (3, 10, 1, 48, 0,   192, 0.00, 1.00, 0),   # a different STREAM on the same track
    (4, 10, 0, 67, 96,  144, 0.50, 0.25, 0),
    (5, 10, 0, 72, 144, 192, 0.75, 0.25, 0),   # junk -- must not be read
)


def _db(path: Path, notes=_NOTES, junk=(5,)) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.executescript("""
        CREATE TABLE tMovement (ID INTEGER PRIMARY KEY);
        CREATE TABLE tEncoding (ID INTEGER PRIMARY KEY, movement INT, source INT,
                                tick_lo INT, tick_hi INT, is_canonical INT);
        CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, source INT);
        CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INT, channel INT, midiNote INT,
                            onset_tick INT, release_tick INT, rawOffset REAL,
                            Duration REAL, bar INT, beat REAL, durationDoubt INT);
        CREATE TABLE tNoteJunk (note INTEGER PRIMARY KEY, reason TEXT);
        INSERT INTO tMovement VALUES (1);
        INSERT INTO tEncoding VALUES (100, 1, 7, 0, 1000, 1);
        INSERT INTO tTrack VALUES (10, 7);
    """)
    conn.executemany(
        "INSERT INTO tNote (ID, track, channel, midiNote, onset_tick, release_tick, "
        "rawOffset, Duration, bar, beat, durationDoubt) VALUES (?,?,?,?,?,?,?,?,1,1.0,?)",
        notes)
    conn.executemany("INSERT INTO tNoteJunk VALUES (?, 'fixture')", [(j,) for j in junk])
    conn.commit()
    return conn


def check_stream_is_track_and_channel(tmp_path: Path) -> None:
    """One track carrying two channels is TWO streams. Keying on the track alone would
    fuse a keyboard's hands into one line and make every melodic interval nonsense."""
    rows = load_movement_notes(_db(tmp_path / "c.db"), 1)
    assert {r.stream for r in rows} == {"10:0", "10:1"}


def check_junk_notes_are_excluded(tmp_path: Path) -> None:
    """REJECT: a note that should not sound. Note 5 carries a tNoteJunk row."""
    rows = load_movement_notes(_db(tmp_path / "c.db"), 1)
    assert 5 not in {r.note_id for r in rows}, "a junk note was decorated"


def check_empty_movement_is_rejected(tmp_path: Path) -> None:
    """REJECT: a movement whose notes are all junk. Returning [] would decorate nothing
    and report success."""
    conn = _db(tmp_path / "c.db", junk=(1, 2, 3, 4, 5))
    with pytest.raises(AssertionError, match="no sounding notes"):
        load_movement_notes(conn, 1)


def check_by_stream_sorts_positionally(tmp_path: Path) -> None:
    """The SQL order is an IDENTITY order (#0193); anything indexing a neighbour must
    re-sort by (offset, midi) first, which is what by_stream does once for everyone."""
    grouped = by_stream(load_movement_notes(_db(tmp_path / "c.db"), 1))
    assert [n.note_id for n in grouped["10:0"]] == [1, 2, 4]
    assert [n.offset for n in grouped["10:0"]] == sorted(n.offset for n in grouped["10:0"])


def check_doubt_quiet_on_a_clean_line() -> None:
    """A monophonic stream: successive onsets, no overrun. The flag must stay 0, or it
    tells a consumer nothing by always firing."""
    a = DecoRow(1, "s", 60, 0.0, 0.25, 1, 1.0, 0)
    b = DecoRow(2, "s", 64, 0.25, 0.25, 1, 2.0, 0)
    assert melodic_doubt(a, b) == 0


def check_doubt_fires_on_a_chord_partner() -> None:
    """REJECT the harmonic reading as melodic: the next note shares the onset, so the
    interval is vertical. This is the case durationDoubt alone does NOT catch."""
    a = DecoRow(1, "s", 60, 0.0, 0.25, 1, 1.0, 0)
    b = DecoRow(2, "s", 64, 0.0, 0.25, 1, 1.0, 0)
    assert melodic_doubt(a, b) == 1


def check_doubt_fires_on_an_overrunning_gate() -> None:
    """REJECT: the note still sounds when the next begins, so the stream is carrying two
    lines and the successor belongs to the other one."""
    a = DecoRow(1, "s", 60, 0.0, 0.25, 1, 1.0, 1)
    b = DecoRow(2, "s", 64, 0.25, 0.25, 1, 2.0, 0)
    assert melodic_doubt(a, b) == 1


def check_last_note_of_a_line_carries_no_doubt() -> None:
    """No successor means no interval, so there is nothing to doubt -- flagging it would
    make a consumer withhold a value that was never claimed."""
    a = DecoRow(1, "s", 60, 0.0, 0.25, 1, 1.0, 1)
    assert melodic_doubt(a, None) == 0
