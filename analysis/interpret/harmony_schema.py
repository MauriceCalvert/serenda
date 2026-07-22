"""Tier-2 harmonic-grid schema (spec T2). Dated snapshot -- method/confidence/run_date.
``rebuild_harmony`` is idempotent."""
from __future__ import annotations

import sqlite3

THARMONY: str = (
    "CREATE TABLE tHarmony ("
    "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, onset REAL, span REAL, "
    "local_key TEXT, root_pc INTEGER, quality TEXT, inversion INTEGER, bass_pc INTEGER, "
    "function TEXT, method TEXT, confidence REAL, run_date TEXT)")


def rebuild_harmony(conn: sqlite3.Connection) -> None:
    conn.execute("DROP VIEW IF EXISTS vHarmony")
    conn.execute("DROP TABLE IF EXISTS tHarmony")
    conn.execute(THARMONY)
    conn.execute("CREATE VIEW vHarmony AS SELECT h.*, p.name FROM tHarmony h "
                 "JOIN tPiece p ON h.piece = p.ID")
    conn.commit()
