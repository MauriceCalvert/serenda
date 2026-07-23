"""End-to-end T6 classification on a synthetic DB (spec T6, E007): a balanced 2-voice
invention with an imitative answer and an arpeggiated soprano must classify
form=fugue, texture=imitative, idiom=arpeggiated.
"""
from __future__ import annotations

import sqlite3

from analysis.interpret.piececlass_build import build_piececlass

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, voice TEXT, midiNote INTEGER,
    Offset REAL, rawOffset REAL, Duration REAL, bar INTEGER, beat REAL);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
CREATE TABLE tTheme (piece INTEGER, voice TEXT, role TEXT);
CREATE TABLE tFigureShape (piece INTEGER, voice TEXT, off_lo REAL, off_hi REAL, shape TEXT);
CREATE TABLE tDurHist (piece INTEGER, voice TEXT, dur REAL, count INTEGER);
CREATE TABLE tCadence (piece INTEGER, is_final INTEGER);
CREATE TABLE tSection (piece INTEGER, phase TEXT, kind TEXT);
CREATE TABLE tPieceMetric (piece INTEGER, note_density REAL);
"""


def _make_db(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1)")
    conn.executemany("INSERT INTO tTrack VALUES (?,?)", [(10, 1), (11, 1)])
    nid = 1
    for track, voice in [(10, "S"), (11, "B")]:                # 10 notes each: balanced
        for k in range(10):
            conn.execute("INSERT INTO tNote VALUES (?,?,?,60,?,?,0.25,1,0.0)",
                         (nid, track, voice, float(k), float(k)))
            nid += 1
    conn.execute("INSERT INTO tMeta VALUES (1,'occasion','invention')")
    conn.executemany("INSERT INTO tTheme VALUES (1,?,?)",
                     [("S", "subject")] * 3 + [("B", "subject")] * 2 + [("B", "answer")])
    conn.executemany("INSERT INTO tFigureShape VALUES (1,'S',0,0,?)",
                     [("arpeggio",)] * 18 + [("scale",)] * 2)
    conn.executemany("INSERT INTO tDurHist VALUES (1,?,?,?)", [("S", 0.25, 10), ("B", 0.25, 10)])
    conn.execute("INSERT INTO tCadence VALUES (1,1)")          # final only -> icad = 0
    conn.executemany("INSERT INTO tSection VALUES (1,?,?)",
                     [("exordium", "C major"), ("conclusion", "C major")])
    conn.execute("INSERT INTO tPieceMetric VALUES (1,20.0)")
    conn.commit()
    conn.close()


def check_invention_classifies_fugue_imitative_arpeggiated(tmp_path) -> None:
    path = str(tmp_path / "pc.db")
    _make_db(path)
    assert build_piececlass(path, "2026-07-23")["pieces"] == 1
    conn = sqlite3.connect(path)
    row = conn.execute("SELECT form_type, idiom, texture FROM tPieceClass WHERE piece = 1"
                       ).fetchone()
    conn.close()
    assert row == ("fugue", "arpeggiated", "imitative")
