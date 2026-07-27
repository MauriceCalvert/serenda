"""End-to-end cadence/section build on a synthetic DB (spec T4, E007): a C-major piece
closing V(deg5)->I(deg1) with the soprano on the tonic must yield exactly one is_final
PAC row at the last bar, and the D017 gate must not flag it (final_unknown == 0).

The second check pins the ORDER BY axis (#0193): `cadence_scan` indexes the bass stream
positionally while storing quantised `Offset`, so the load must order on `Offset`, not
`rawOffset`. Its fixture makes the two axes disagree and REJECTS the old ordering.
"""
from __future__ import annotations

import sqlite3

from analysis.interpret.cadence_build import build_cadences

# (id, voice, midi, offset, rawOffset, dur, bar): S opening, V approach (G3=deg5), I
# arrival (C3=deg1) on the bar-2 downbeat, soprano C5 (deg1) at the arrival -> a PAC.
_NOTES = [(1, "S", 72, 0.0, 0.0, 1.0, 1), (2, "B", 55, 0.75, 0.75, 0.25, 1),
          (3, "B", 48, 1.0, 1.0, 1.0, 2), (4, "S", 72, 1.0, 1.0, 1.0, 2)]
_DEG = {1: 1, 2: 5, 3: 1, 4: 1}                     # home-key scale degrees
_BS = {1: 1.0, 2: 0.25, 3: 1.0, 4: 1.0}            # arrival on a downbeat

# Same close, but with an extra bass note whose rawOffset ORDER IS INVERTED against its
# Offset order: on the Offset axis the approach is note 3 (deg5, -> PAC); on the rawOffset
# axis note 2 (deg2) sorts last before the arrival instead, giving IAC. Both are plausible
# outputs, which is what makes the wrong axis silent (spec R1).
_SKEW_NOTES = [(1, "S", 72, 0.0, 0.0, 1.0, 1),
               (2, "B", 50, 0.50, 0.80, 0.25, 1),   # Offset FIRST, rawOffset SECOND
               (3, "B", 55, 0.75, 0.70, 0.25, 1),   # Offset SECOND, rawOffset FIRST
               (4, "B", 48, 1.0, 1.0, 1.0, 2), (5, "S", 72, 1.0, 1.0, 1.0, 2)]
_SKEW_DEG = {1: 1, 2: 2, 3: 5, 4: 1, 5: 1}
_SKEW_BS = {1: 1.0, 2: 0.25, 3: 0.25, 4: 1.0, 5: 1.0}

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, voice TEXT, midiNote INTEGER,
    Offset REAL, rawOffset REAL, Duration REAL, bar INTEGER, beat REAL);
CREATE TABLE tNoteDeco (note_id INTEGER, piece INTEGER, degree INTEGER, beat_strength REAL);
CREATE TABLE tNoteRole (note_id INTEGER, piece INTEGER, local_degree INTEGER);
CREATE TABLE tKeyArea (piece INTEGER, bar_lo INTEGER, bar_hi INTEGER, key TEXT, mode TEXT);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
"""


def _make_db(path: str, notes: list[tuple], deg: dict[int, int],
             bs: dict[int, float]) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1, 'synthetic')")
    conn.execute("INSERT INTO tTrack VALUES (1, 1)")
    conn.executemany("INSERT INTO tNote VALUES (?,1,?,?,?,?,?,?,0.0)", notes)
    conn.executemany("INSERT INTO tNoteDeco VALUES (?,1,?,?)",
                     [(i, deg[i], bs[i]) for i in deg])
    conn.executemany("INSERT INTO tNoteRole VALUES (?,1,?)", [(i, deg[i]) for i in deg])
    conn.execute("INSERT INTO tKeyArea VALUES (1, 1, 2, 'C major', 'major')")
    conn.executemany("INSERT INTO tMeta VALUES (1,?,?)",
                     [("keypitch", "C"), ("keymode", "major")])
    conn.commit()
    conn.close()


def _finals(path: str) -> list[tuple]:
    conn = sqlite3.connect(path)
    rows = conn.execute("SELECT bar, type, strength, is_final FROM tCadence "
                        "WHERE is_final = 1").fetchall()
    conn.close()
    return rows


def check_final_cadence_is_pac_and_gate_passes(tmp_path) -> None:
    path = str(tmp_path / "cad.db")
    _make_db(path, _NOTES, _DEG, _BS)
    report = build_cadences(path, "2026-07-23")
    assert report["pieces"] == 1 and report["final_unknown"] == 0
    conn = sqlite3.connect(path)
    n_sec = conn.execute("SELECT COUNT(*) FROM tSection").fetchone()[0]
    conn.close()
    assert _finals(path) == [(2, "PAC", 5, 1)]         # one final PAC at the last bar
    assert n_sec == 1                                  # 2-bar piece -> single section


def check_approach_note_comes_from_the_offset_axis(tmp_path) -> None:
    """#0193 reject fixture: ordering the bass stream by rawOffset picks note 2 (deg2)
    as the approach and yields IAC. Only the Offset axis gives the true V->I PAC."""
    path = str(tmp_path / "skew.db")
    _make_db(path, _SKEW_NOTES, _SKEW_DEG, _SKEW_BS)
    report = build_cadences(path, "2026-07-23")
    assert report["pieces"] == 1 and report["cadences"] == 1
    assert _finals(path) == [(2, "PAC", 5, 1)], "approach read off the rawOffset axis"
