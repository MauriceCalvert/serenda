"""Falsifiable tests for the timing-provenance scan (requantisation spec S3/S7-2, E007).

Four pieces exercise every branch, and two of them are REJECT fixtures the checker must
handle correctly or it is worthless:
  1  every value on the coarse grid                      -> clean, coarse
  2  one value needing the FINE grid (nested triplet)    -> clean, rescued by escalation
  3  one rawOffset on no small rational grid             -> flagged
  4  one rawDURATION on no small rational grid           -> flagged (both columns count)
Piece 2 is what a single-grid checker gets wrong: it would flag a perfectly notatable
piece. Pieces 3 and 4 are what a generous-denominator checker gets wrong: it would fit
performance noise and call it notation (spec D2/R2).
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import provenance
from tools.bach_clean.constants import TIMING_GRID_COARSE, TIMING_GRID_FINE

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, rawOffset REAL, rawDuration REAL);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
"""
_OFF_GRID = 1.0 / 7.0       # 3840/7 and 23040/7 are both non-integral
_NESTED = 1.0 / 9.0         # 23040/9 = 2560, but 3840/9 is not an integer
# (piece, rawOffset, rawDuration)
_NOTES = [(1, 0.0, 0.25), (1, 0.25, 0.25), (1, 1.0 / 3.0, 0.25),
          (2, 0.0, 0.25), (2, _NESTED, 0.25),
          (3, 0.0, 0.25), (3, _OFF_GRID, 0.25),
          (4, 0.0, 0.25), (4, 0.5, _OFF_GRID)]


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.executemany("INSERT INTO tPiece VALUES (?)", [(p,) for p in (1, 2, 3, 4)])
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10 * p, p) for p in (1, 2, 3, 4)])
    conn.executemany("INSERT INTO tNote (track, rawOffset, rawDuration) VALUES (?,?,?)",
                     [(10 * p, o, d) for p, o, d in _NOTES])
    return conn


def _meta(conn: sqlite3.Connection, typ: str) -> dict[int, str]:
    return {int(p): v for p, v in
            conn.execute("SELECT piece, value FROM tMeta WHERE type = ?", (typ,))}


def check_note_grid_escalates_then_gives_up() -> None:
    assert provenance.note_grid(0.25, 0.25) == TIMING_GRID_COARSE
    assert provenance.note_grid(1.0 / 3.0, 0.25) == TIMING_GRID_COARSE   # triplets are coarse
    assert provenance.note_grid(_NESTED, 0.25) == TIMING_GRID_FINE       # escalation needed
    assert provenance.note_grid(_OFF_GRID, 0.25) is None                 # never a nearest fit
    assert provenance.note_grid(0.25, _OFF_GRID) is None                 # duration counts too


def check_flags_only_the_genuinely_off_grid_pieces() -> None:
    conn = _db()
    report = provenance.run(conn)
    assert report == {"timing_scanned": 4, "timing_coarse_exact": 1,
                      "timing_fine_rescued": 1, "timing_unreliable": 2}
    flags = _meta(conn, "timing_unreliable")
    assert set(flags) == {3, 4}, "escalation must not flag the nested-triplet piece"
    assert set(flags.values()) == {"off_grid"}
    exact = _meta(conn, "timing_exactness")
    assert set(exact) == {1, 2, 3, 4}                    # measured for EVERY piece
    assert exact[2] == "1.000000"                        # reject: a coarse-only scan says 0.5
    assert exact[3] == "0.500000" and exact[4] == "0.500000"


def check_rescan_replaces_rather_than_accumulates() -> None:
    conn = _db()
    provenance.run(conn)
    provenance.run(conn)
    assert len(_meta(conn, "timing_exactness")) == 4
    assert len(_meta(conn, "timing_unreliable")) == 2
