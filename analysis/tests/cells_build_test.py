"""End-to-end T5 vocabulary build on a synthetic DB (spec T5, E007): a cell in ONE of 25
pieces (repeated 7x inside it) must label ``distinctive``; a cell in ALL 25 must label
``genre-general`` -- the df-only guard, tf notwithstanding.
"""
from __future__ import annotations

import sqlite3

from analysis.interpret.cells_build import build_cells

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, voice TEXT, midiNote INTEGER,
    Offset REAL, rawOffset REAL, Duration REAL, bar INTEGER, beat REAL);
CREATE TABLE tNoteDeco (note_id INTEGER, piece INTEGER, mel_interval INTEGER);
"""


def _note(conn, nid, track, voice, off, mel, pid) -> None:
    conn.execute("INSERT INTO tNote VALUES (?,?,?,60,?,?,1.0,1,0.0)", (nid, track, voice, off, off))
    conn.execute("INSERT INTO tNoteDeco VALUES (?,?,?)", (nid, pid, mel))


def _make_db(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    nid, tid = 1, 1
    for pid in range(1, 26):                          # 25 pieces
        conn.execute("INSERT INTO tPiece VALUES (?)", (pid,))
        conn.execute("INSERT INTO tTrack VALUES (?,?)", (tid, pid))
        for k, mel in enumerate([-2, -2, -1, None]):  # the (-2,-2,-1) cliche in every piece
            _note(conn, nid, tid, "S", float(k), mel, pid)
            nid += 1
        tid += 1
        if pid == 1:                                  # piece 1 alone carries (7,7,7), 7x
            conn.execute("INSERT INTO tTrack VALUES (?,?)", (tid, pid))
            for k in range(10):
                _note(conn, nid, tid, "B", float(k), 7 if k < 9 else None, pid)
                nid += 1
            tid += 1
    conn.commit()
    conn.close()


def check_single_witness_distinctive_ubiquitous_general(tmp_path) -> None:
    path = str(tmp_path / "cells.db")
    _make_db(path)
    report = build_cells(path, "2026-07-23")
    assert report["pieces"] == 25
    conn = sqlite3.connect(path)
    # (7,7,7): one witness, repeated 7x -> distinctive despite the high tf.
    assert conn.execute("SELECT df, tf, label FROM tCell WHERE intervals = '7,7,7'"
                        ).fetchone() == (1, 7, "distinctive")
    # (-2,-2,-1): present in all 25 -> genre-general.
    assert conn.execute("SELECT df, label FROM tCell WHERE intervals = '-2,-2,-1'"
                        ).fetchone() == (25, "genre-general")
    # occurrences locate the distinctive cell 7x in piece 1.
    assert conn.execute("SELECT COUNT(*) FROM tCellOccurrence o JOIN tCell c ON o.cell = c.id "
                        "WHERE c.intervals = '7,7,7'").fetchone()[0] == 7
    conn.close()
