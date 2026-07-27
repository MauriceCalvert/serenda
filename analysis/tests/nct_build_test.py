"""End-to-end NCT-role build over a synthetic DB (spec T3, E007): the driver must read
a passing tone as ``passing`` (not chord) and R015-flag a leapt-to-and-from dissonance,
and must enrich each note with its LOCAL-key degree from ``tKeyArea``.
"""
from __future__ import annotations

import sqlite3

from analysis.interpret.nct_build import build_roles

# One C-major voice: C-D-E (D is a passing tone in the C span), then D-A-C where A (pc9)
# is leapt TO (+7) and leapt FROM (+3) inside a G-major span -- the R015 anomaly.
_NOTES = [(1, "S", 60, 0.0), (2, "S", 62, 0.25), (3, "S", 64, 0.5),
          (4, "S", 62, 1.0), (5, "S", 69, 1.25), (6, "S", 72, 1.5)]
_BARS = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2}
# tNoteDeco.mel_interval = departure to the next same-voice note (last is None).
_DECO = [(1, 2, 1.0), (2, 2, 0.5), (3, -2, 0.5), (4, 7, 1.0), (5, 3, 0.25), (6, None, 0.5)]
_HARM = [(0.0, 1.0, 0, "major"), (1.0, 1.0, 7, "major")]     # C span, then G span

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, voice TEXT, midiNote INTEGER,
    Offset REAL, rawOffset REAL, Duration REAL, bar INTEGER, beat REAL);
CREATE TABLE tNoteDeco (note_id INTEGER, piece INTEGER, mel_interval INTEGER,
    beat_strength REAL, degree INTEGER);
CREATE TABLE tVertical (piece INTEGER, offset REAL, voice_hi TEXT, voice_lo TEXT,
    semitones INTEGER, interval_class INTEGER, consonance TEXT);
CREATE TABLE tHarmony (piece INTEGER, onset REAL, span REAL, root_pc INTEGER, quality TEXT);
CREATE TABLE tKeyArea (piece INTEGER, bar_lo INTEGER, bar_hi INTEGER, key TEXT, mode TEXT);
CREATE TABLE tTimeSignature (piece INTEGER, numerator INTEGER, denominator INTEGER, onset REAL);
"""


def _make_db(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1, 'synthetic')")
    conn.execute("INSERT INTO tTrack VALUES (1, 1)")
    conn.executemany("INSERT INTO tNote VALUES (?,1,?,?,?,?,0.25,?,0.0)",
                     [(i, v, m, o, o, _BARS[i]) for i, v, m, o in _NOTES])
    conn.executemany("INSERT INTO tNoteDeco VALUES (?,1,?,?,0)", _DECO)
    conn.executemany("INSERT INTO tHarmony VALUES (1,?,?,?,?)", _HARM)
    conn.execute("INSERT INTO tKeyArea VALUES (1, 1, 2, 'C major', 'major')")
    conn.execute("INSERT INTO tTimeSignature VALUES (1, 4, 4, 0.0)")
    conn.commit()
    conn.close()


def check_driver_labels_passing_and_flags_leapt_dissonance(tmp_path) -> None:
    path = str(tmp_path / "synthetic.db")
    _make_db(path)
    report = build_roles(path, "2026-07-22")
    assert report == {"pieces": 1, "notes": 6, "flagged": 2}
    conn = sqlite3.connect(path)
    rows = {nid: (role, flag, key, deg) for nid, role, flag, key, deg in conn.execute(
        "SELECT note_id, role, flagged, local_key, local_degree FROM tNoteRole")}
    conn.close()
    assert rows[2] == ("passing", 0, "C major", 2)         # passing tone, local degree 2
    assert rows[5][0] != "chord" and rows[5][1] == 1       # leapt dissonance, R015-flagged
    assert rows[1][0] == "chord"                           # the opening C is a chord tone
