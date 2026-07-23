"""Tier-2 vocabulary schema (spec T5). Dated snapshots (method/run_date) keyed to
``tPiece.ID`` -- never mutate tNote. ``tCell`` is the mined-cell vocabulary with its
df/idf/distinctiveness label; ``tCellOccurrence`` locates each cell in the corpus.
``rebuild_cells`` is idempotent."""
from __future__ import annotations

import sqlite3

TCELL: str = (
    "CREATE TABLE tCell ("
    "id INTEGER PRIMARY KEY, n INTEGER, intervals TEXT, df INTEGER, tf INTEGER, "
    "idf REAL, label TEXT, method TEXT, run_date TEXT)")

TCELLOCC: str = (
    "CREATE TABLE tCellOccurrence ("
    "id INTEGER PRIMARY KEY, cell INTEGER NOT NULL, piece INTEGER NOT NULL, voice TEXT, "
    "off_lo REAL, off_hi REAL, method TEXT, run_date TEXT)")


def rebuild_cells(conn: sqlite3.Connection) -> None:
    conn.execute("DROP VIEW IF EXISTS vCell")
    conn.execute("DROP TABLE IF EXISTS tCellOccurrence")
    conn.execute("DROP TABLE IF EXISTS tCell")
    conn.execute(TCELL)
    conn.execute(TCELLOCC)
    conn.execute("CREATE INDEX iCellOcc ON tCellOccurrence (cell)")
    conn.execute("CREATE VIEW vCell AS SELECT o.piece, p.name, o.voice, o.off_lo, o.off_hi, "
                 "c.intervals, c.df, c.idf, c.label FROM tCellOccurrence o "
                 "JOIN tCell c ON o.cell = c.id JOIN tPiece p ON o.piece = p.ID")
    conn.commit()
