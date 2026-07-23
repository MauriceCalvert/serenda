"""Falsifiable tests for the tNote.bar rebar hygiene step (spec S5 / E007, #0155).

Accepts: a constant-metre piece with a stray garbage bar is scrubbed to the metre-correct
value. Rejects: a metre-suspect piece (systematic disagreement with the single-metre
formula) is FLAGGED and its bars are left untouched -- never silently rebarred wrong.
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import rebar

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, Offset REAL, bar INTEGER);
CREATE TABLE tTimeSignature (piece INTEGER, numerator INTEGER, denominator INTEGER);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
"""


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.executemany("INSERT INTO tPiece VALUES (?)", [(1,), (2,)])
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10, 1), (20, 2)])
    conn.executemany("INSERT INTO tTimeSignature VALUES (?,4,4)", [(1,), (2,)])
    # piece 1: 150 constant-metre notes, bars correct except ONE stray (0.67% < 1%).
    p1 = [(1000 + i, 10, float(i), i + 1) for i in range(150)]
    p1[0] = (1000, 10, 0.0, 9999)                          # the stray garbage bar
    # piece 2: 50 notes whose stored bars follow a DIFFERENT scale (metre-suspect, 98%).
    p2 = [(2000 + i, 20, float(i), 2 * i + 1) for i in range(50)]
    conn.executemany("INSERT INTO tNote VALUES (?,?,?,?)", p1 + p2)
    return conn


def check_stray_scrubbed_but_meter_suspect_flagged() -> None:
    conn = _db()
    assert rebar.run(conn) == {"rebarred": 1, "flagged_metre": 1, "notes_fixed": 1}
    # piece 1: the stray 9999 becomes the metre-correct bar 1; the piece is not flagged.
    assert conn.execute("SELECT bar FROM tNote WHERE ID = 1000").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM tMeta WHERE piece=1 AND type='bar_unreliable'"
                        ).fetchone()[0] == 0
    # reject: piece 2 is flagged and its bars are LEFT UNTOUCHED (not rebarred to floor).
    assert conn.execute("SELECT COUNT(*) FROM tMeta WHERE piece=2 AND type='bar_unreliable'"
                        ).fetchone()[0] == 1
    assert conn.execute("SELECT bar FROM tNote WHERE ID = 2010").fetchone()[0] == 21


def check_clean_piece_rebarred_with_nothing_to_fix() -> None:
    conn = _db()
    conn.execute("DELETE FROM tNote WHERE track = 20")         # drop the metre-suspect piece
    conn.execute("UPDATE tNote SET bar = 1 WHERE ID = 1000")   # remove the stray -> all correct
    rep = rebar.run(conn)
    assert rep["notes_fixed"] == 0 and rep["flagged_metre"] == 0 and rep["rebarred"] == 1
