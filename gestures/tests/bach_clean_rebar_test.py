"""Falsifiable tests for the segment-aware tNote.bar/beat rebar (spec S5 / E007, #0189, #0194).
Both are derived from Offset + the per-change tTimeSignature, so a pickup / metre change is
barred correctly -- a naive single-metre floor would misalign the body after a pickup -- and
beat cannot drift out of step with bar the way it did when it was carried through from the
upstream extractor.
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import rebar

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, Offset REAL, bar INTEGER, beat REAL);
CREATE TABLE tTimeSignature (piece INTEGER, numerator INTEGER, denominator INTEGER, onset REAL);
"""


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.executemany("INSERT INTO tPiece VALUES (?)", [(1,), (2,)])
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10, 1), (20, 2)])
    # piece 1: single 4/4 (bar_len 1.0); 4 notes with WRONG stored bars -> rebar fixes them.
    conn.execute("INSERT INTO tTimeSignature VALUES (1, 4, 4, 0.0)")
    conn.executemany("INSERT INTO tNote (ID,track,Offset,bar,beat) VALUES (?,10,?,99,7.0)",
                     [(i, float(i)) for i in range(4)])
    # piece 2: a 1/4 pickup then a 2/2 body -> the pickup is bar 1, the body starts at bar 2.
    conn.executemany("INSERT INTO tTimeSignature VALUES (2,?,?,?)", [(1, 4, 0.0), (2, 2, 0.25)])
    conn.executemany("INSERT INTO tNote (ID,track,Offset,bar,beat) VALUES (?,20,?,0,7.0)",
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


def check_beat_is_recomputed_in_denominator_units() -> None:
    # #0194: beat is 1-based in the SEGMENT's denominator units, and every stored value must be
    # overwritten -- the fixtures all carry a bogus 7.0 that no correct arithmetic produces.
    conn = _db()
    report = rebar.run(conn)
    assert report["beats_fixed"] == 8, report        # every note in both pieces
    p1 = [b for (b,) in conn.execute("SELECT beat FROM tNote WHERE track=10 ORDER BY Offset")]
    # 4/4, notes on whole-note offsets 0..3: each is the DOWNBEAT of its own bar.
    assert p1 == [1.0, 1.0, 1.0, 1.0]
    p2 = [b for (b,) in conn.execute("SELECT beat FROM tNote WHERE track=20 ORDER BY Offset")]
    # offset 0.00 -> the 1/4 pickup bar, beat 1
    # offset 0.25 -> first 2/2 bar, beat 1;  1.25 and 2.25 -> beats 1 of bars 3 and 4
    assert p2 == [1.0, 1.0, 1.0, 1.0]


def check_beat_tracks_position_inside_the_bar() -> None:
    # The reject the old code could not fail: with bar recomputed but beat carried through,
    # two notes a bar apart keep the SAME beat while sitting at different points in their bars.
    # 3/4 (bar_len 0.75), denominator 4 -> beat = 1 + offset_in_bar * 4.
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1)")
    conn.execute("INSERT INTO tTrack VALUES (10, 1)")
    conn.execute("INSERT INTO tTimeSignature VALUES (1, 3, 4, 0.0)")
    #        beat 1    beat 2     beat 3     bar 2 beat 1   bar 2 beat 2.5 (an off-beat 8th)
    offsets = [0.0,     0.25,      0.5,       0.75,          0.75 + 0.375]
    conn.executemany("INSERT INTO tNote (ID,track,Offset,bar,beat) VALUES (?,10,?,1,1.0)",
                     list(enumerate(offsets)))
    rebar.run(conn)
    got = [(b, bt) for b, bt in
           conn.execute("SELECT bar, beat FROM tNote WHERE track=10 ORDER BY Offset")]
    assert got == [(1, 1.0), (1, 2.0), (1, 3.0), (2, 1.0), (2, 2.5)], got
    # The stored 1.0 on every row is what a bar-only rebar leaves behind: bar goes 1,1,1,2,2
    # correctly while beat stays 1.0 throughout. Only the last two rows distinguish the two
    # implementations, so the fixture would be toothless without them.
