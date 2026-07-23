"""Tier-2 thematic schema (spec T5). Dated snapshot (method/confidence/run_date) keyed to
``tPiece.ID`` -- never mutate tNote. ``ref_lo``/``ref_hi`` point a subject/answer at the
head it restates. ``rebuild_theme`` is idempotent."""
from __future__ import annotations

import sqlite3

TTHEME: str = (
    "CREATE TABLE tTheme ("
    "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, voice TEXT, off_lo REAL, off_hi REAL, "
    "role TEXT, ref_lo REAL, ref_hi REAL, method TEXT, confidence REAL, run_date TEXT)")


def rebuild_theme(conn: sqlite3.Connection) -> None:
    conn.execute("DROP VIEW IF EXISTS vTheme")
    conn.execute("DROP TABLE IF EXISTS tTheme")
    conn.execute(TTHEME)
    conn.execute("CREATE VIEW vTheme AS SELECT t.*, p.name FROM tTheme t "
                 "JOIN tPiece p ON t.piece = p.ID")
    conn.commit()
