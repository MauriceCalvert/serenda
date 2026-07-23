"""End-to-end cadence/section build on a synthetic DB (spec T4, E007): a C-major piece
closing V(deg5)->I(deg1) with the soprano on the tonic must yield exactly one is_final
PAC row at the last bar, and the D017 gate must not flag it (final_unknown == 0).
"""
from __future__ import annotations

import sqlite3

from analysis.interpret.cadence_build import build_cadences

# (id, voice, midi, offset, dur, bar): S opening, V approach (G3=deg5), I arrival (C3=deg1)
# on the bar-2 downbeat, soprano C5 (deg1) at the arrival -> a textbook PAC.
_NOTES = [(1, "S", 72, 0.0, 1.0, 1), (2, "B", 55, 0.75, 0.25, 1),
          (3, "B", 48, 1.0, 1.0, 2), (4, "S", 72, 1.0, 1.0, 2)]
_DEG = {1: 1, 2: 5, 3: 1, 4: 1}                     # home-key scale degrees
_BS = {1: 1.0, 2: 0.25, 3: 1.0, 4: 1.0}            # arrival on a downbeat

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


def _make_db(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1, 'synthetic')")
    conn.execute("INSERT INTO tTrack VALUES (1, 1)")
    conn.executemany("INSERT INTO tNote VALUES (?,1,?,?,?,?,?,?,0.0)",
                     [(i, v, m, o, o, d, b) for i, v, m, o, d, b in _NOTES])
    conn.executemany("INSERT INTO tNoteDeco VALUES (?,1,?,?)",
                     [(i, _DEG[i], _BS[i]) for i in _DEG])
    conn.executemany("INSERT INTO tNoteRole VALUES (?,1,?)", [(i, _DEG[i]) for i in _DEG])
    conn.execute("INSERT INTO tKeyArea VALUES (1, 1, 2, 'C major', 'major')")
    conn.executemany("INSERT INTO tMeta VALUES (1,?,?)",
                     [("keypitch", "C"), ("keymode", "major")])
    conn.commit()
    conn.close()


def check_final_cadence_is_pac_and_gate_passes(tmp_path) -> None:
    path = str(tmp_path / "cad.db")
    _make_db(path)
    report = build_cadences(path, "2026-07-23")
    assert report["pieces"] == 1 and report["final_unknown"] == 0
    conn = sqlite3.connect(path)
    finals = conn.execute("SELECT bar, type, strength, is_final FROM tCadence "
                          "WHERE is_final = 1").fetchall()
    n_sec = conn.execute("SELECT COUNT(*) FROM tSection").fetchone()[0]
    conn.close()
    assert finals == [(2, "PAC", 5, 1)]                # one final PAC at the last bar
    assert n_sec == 1                                  # 2-bar piece -> single section
