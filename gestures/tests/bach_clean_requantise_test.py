"""Falsifiable tests for the OFFSET requantise phase (requantisation spec S7-4 / E007).

The upstream quantiser's onset lattice is binary, so a triplet onset is stored displaced
while the truth survives in `rawOffset` (spec S2.3). These fixtures encode that damage and
require it undone, plus the two REJECT cases the phase must refuse to touch: a
`timing_unreliable` piece and a `bar_unreliable` one. Durations belong to `durations` (D7)
and this phase must not write them.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from tools.bach_clean import rational, requantise
from tools.bach_clean.constants import TIMING_GRID_COARSE

_THIRD = 1.0 / 3.0
_OFF_GRID = 1.0 / 7.0

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, Offset REAL, rawOffset REAL,
    Duration REAL, rawDuration REAL, bar INTEGER);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
"""
# (id, piece, storedOffset, rawOffset) -- stored is what the binary quantiser left behind.
_NOTES = [
    (1, 1, 0.0, 0.0),            # piece 1: already right
    (2, 1, 0.5, 0.375),          # piece 1: a dotted-quarter position, snapped to the half
    (3, 2, 0.25, _THIRD),        # piece 2: a triplet -- no binary onset can hold it
    (4, 3, 0.25, _OFF_GRID),     # piece 3: flagged timing_unreliable -> untouched
    (5, 4, 0.25, 0.375),         # piece 4: flagged bar_unreliable   -> untouched
]
_FLAGS = [(3, "timing_unreliable", "off_grid"), (4, "bar_unreliable", "fallback_meter")]


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.executemany("INSERT INTO tPiece VALUES (?)", [(p,) for p in (1, 2, 3, 4)])
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10 * p, p) for p in (1, 2, 3, 4)])
    conn.executemany(
        "INSERT INTO tNote (ID, track, Offset, rawOffset, Duration, rawDuration, bar) "
        "VALUES (?,?,?,?,0.25,0.25,7)", [(i, 10 * p, o, ro) for i, p, o, ro in _NOTES])
    conn.executemany("INSERT INTO tMeta VALUES (?,?,?)", _FLAGS)
    return conn


def _off(conn: sqlite3.Connection, nid: int) -> float:
    return conn.execute("SELECT Offset FROM tNote WHERE ID = ?", (nid,)).fetchone()[0]


def check_snap_returns_the_exact_rational() -> None:
    assert rational.snap(0.375, TIMING_GRID_COARSE) == Fraction(3, 8)
    assert rational.snap(_THIRD, TIMING_GRID_COARSE) == Fraction(1, 3)   # lowest terms
    assert rational.snap(0.0, TIMING_GRID_COARSE) == Fraction(0, 1)


def check_displaced_onsets_are_restored() -> None:
    conn = _db()
    assert requantise.run(conn) == {"requantised": 2, "requantise_skipped": 2,
                                    "offsets_changed": 2}
    assert _off(conn, 1) == 0.0
    assert _off(conn, 2) == 0.375        # the dotted-quarter position, no longer the half
    assert _off(conn, 3) == _THIRD       # a position the binary lattice cannot hold


def check_flagged_pieces_are_left_exactly_as_found() -> None:
    """Reject fixture: whole-piece granularity (D3) + flag-never-transform (D4)."""
    conn = _db()
    requantise.run(conn)
    assert _off(conn, 4) == 0.25, "timing_unreliable piece was requantised"
    assert _off(conn, 5) == 0.25, "bar_unreliable piece was requantised"


def check_duration_and_bar_are_left_to_their_owners() -> None:
    """This phase writes Offset alone: `durations` owns Duration (D7), rebar owns bar (S5.4)."""
    conn = _db()
    requantise.run(conn)
    rows = conn.execute("SELECT Duration, bar FROM tNote ORDER BY ID").fetchall()
    assert rows == [(0.25, 7)] * 5


def check_rerun_is_a_fixed_point() -> None:
    conn = _db()
    requantise.run(conn)
    assert requantise.run(conn)["offsets_changed"] == 0
    assert _off(conn, 2) == 0.375
