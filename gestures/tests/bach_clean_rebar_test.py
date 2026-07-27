"""Falsifiable tests for the segment-aware tNote.bar rebar (spec S5 / E007, #0189). Bar is
derived from Offset + the per-change tTimeSignature, so a pickup / metre change is barred
correctly -- a naive single-metre floor would misalign the body after a pickup.
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import rebar

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, Offset REAL, bar INTEGER);
CREATE TABLE tTimeSignature (piece INTEGER, numerator INTEGER, denominator INTEGER, onset REAL);
"""


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.executemany("INSERT INTO tPiece VALUES (?)", [(1,), (2,)])
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10, 1), (20, 2)])
    # piece 1: single 4/4 (bar_len 1.0); 4 notes with WRONG stored bars -> rebar fixes them.
    conn.execute("INSERT INTO tTimeSignature VALUES (1, 4, 4, 0.0)")
    conn.executemany("INSERT INTO tNote (ID,track,Offset,bar) VALUES (?,10,?,99)",
                     [(i, float(i)) for i in range(4)])
    # piece 2: a 1/4 pickup then a 2/2 body -> the pickup is bar 1, the body starts at bar 2.
    conn.executemany("INSERT INTO tTimeSignature VALUES (2,?,?,?)", [(1, 4, 0.0), (2, 2, 0.25)])
    conn.executemany("INSERT INTO tNote (ID,track,Offset,bar) VALUES (?,20,?,0)",
                     [(10, 0.0), (11, 0.25), (12, 1.25), (13, 2.25)])
    return conn


def check_segment_aware_rebar_handles_pickup() -> None:
    conn = _db()
    assert rebar.run(conn)["rebarred"] == 2
    p1 = [b for (b,) in conn.execute("SELECT bar FROM tNote WHERE track=10 ORDER BY Offset")]
    p2 = [b for (b,) in conn.execute("SELECT bar FROM tNote WHERE track=20 ORDER BY Offset")]
    assert p1 == [1, 2, 3, 4]                    # single 4/4: the stray 99 bars scrubbed
    # reject: a naive single-metre floor(offset/bar_len)+1 gives [1,1,2,3] (body misaligned);
    # segment-aware puts the pickup in bar 1 and the 2/2 body in bars 2..4.
    assert p2 == [1, 2, 3, 4]
