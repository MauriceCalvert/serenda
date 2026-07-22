"""Tier-2 NCT-role schema (spec T3). Parallel table keyed to ``tNote.ID`` -- never
mutates ``tNote`` (E008). Dated snapshot: method/confidence/run_date. ``flagged`` is the
R015 dissonance-treatment filter result. ``rebuild_roles`` is idempotent."""
from __future__ import annotations

import sqlite3

TNOTEROLE: str = (
    "CREATE TABLE tNoteRole ("
    "note_id INTEGER PRIMARY KEY REFERENCES tNote(ID) ON DELETE CASCADE, "
    "piece INTEGER NOT NULL, role TEXT, confidence REAL, flagged INTEGER, "
    "local_key TEXT, local_degree INTEGER, local_inflection INTEGER, "
    "method TEXT, run_date TEXT)")

_VNOTEROLE: str = (
    "CREATE VIEW vNoteRole AS SELECT r.note_id, r.piece, p.name, n.midiNote, n.bar, "
    "n.beat, d.degree AS home_degree, r.role, r.confidence, r.flagged, r.local_key, "
    "r.local_degree, r.local_inflection, r.method, r.run_date "
    "FROM tNoteRole r JOIN tNote n ON r.note_id = n.ID "
    "JOIN tPiece p ON r.piece = p.ID "
    "LEFT JOIN tNoteDeco d ON d.note_id = r.note_id")


def rebuild_roles(conn: sqlite3.Connection) -> None:
    conn.execute("DROP VIEW IF EXISTS vNoteRole")
    conn.execute("DROP TABLE IF EXISTS tNoteRole")
    conn.execute(TNOTEROLE)
    conn.execute(_VNOTEROLE)
    conn.commit()
