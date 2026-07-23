"""End-to-end T5 thematic build on a synthetic DB (spec T5, E007): a head stated in the
early voice and copied (lagged) in another voice yields head + answer; two non-imitative
lines yield the head only -- no answer, no subject.
"""
from __future__ import annotations

import sqlite3

from analysis.interpret.theme_build import build_themes

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, voice TEXT, midiNote INTEGER,
    Offset REAL, rawOffset REAL, Duration REAL, bar INTEGER, beat REAL);
CREATE TABLE tNoteDeco (note_id INTEGER, piece INTEGER, mel_interval INTEGER);
"""
_HEAD = [2, -2, 1, -1, 2, None]


def _make_db(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    conn.executemany("INSERT INTO tPiece VALUES (?)", [(1,), (2,)])
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10, 1), (11, 1), (20, 2), (21, 2)])
    notes: list = []

    def add(track, voice, start, mels, pid):
        for k, mel in enumerate(mels):
            notes.append((len(notes) + 1, track, voice, float(start + k), pid, mel))

    add(10, "S", 0.0, _HEAD, 1)                       # piece 1: head in S
    add(11, "B", 1.0, _HEAD, 1)                       # piece 1: exact copy lagged in B -> answer
    add(20, "S", 0.0, _HEAD, 2)                       # piece 2: head in S
    add(21, "B", 0.0, [5, 5, 5, 5, 5, None], 2)       # piece 2: non-imitative run -> no answer
    for nid, track, voice, off, pid, mel in notes:
        conn.execute("INSERT INTO tNote VALUES (?,?,?,60,?,?,1.0,1,0.0)",
                     (nid, track, voice, off, off))
        conn.execute("INSERT INTO tNoteDeco VALUES (?,?,?)", (nid, pid, mel))
    conn.commit()
    conn.close()


def check_answer_only_on_real_imitation(tmp_path) -> None:
    path = str(tmp_path / "theme.db")
    _make_db(path)
    rep = build_themes(path, "2026-07-23")
    assert rep == {"pieces": 2, "head": 2, "subject": 0, "answer": 1}
    conn = sqlite3.connect(path)
    p1 = conn.execute("SELECT voice, off_lo, role FROM tTheme WHERE piece = 1 "
                      "ORDER BY off_lo").fetchall()
    conn_roles2 = [r for (r,) in conn.execute("SELECT role FROM tTheme WHERE piece = 2")]
    conn.close()
    assert ("S", 0.0, "head") in p1 and ("B", 1.0, "answer") in p1
    # reject fixture: the non-imitative piece has the head and nothing else.
    assert conn_roles2 == ["head"]
