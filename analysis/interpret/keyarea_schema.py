"""Tier-2 parallel-table schema (spec T0). Every row carries ``method`` +
``confidence`` + ``run_date`` -- a dated snapshot, not byte-compared to the past
(E008). ``rebuild_keyarea`` is idempotent. Later spine layers (harmonic grid, NCT,
cadence, form) add their own tables here as they are built.
"""
from __future__ import annotations

import sqlite3

TKEYAREA: str = (
    "CREATE TABLE tKeyArea ("
    "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, bar_lo INTEGER, bar_hi INTEGER, "
    "key TEXT, mode TEXT, method TEXT, confidence REAL, run_date TEXT)")


def rebuild_keyarea(conn: sqlite3.Connection) -> None:
    """Drop + recreate ``tKeyArea`` (re-runnable)."""
    conn.execute("DROP VIEW IF EXISTS vKeyArea")
    conn.execute("DROP TABLE IF EXISTS tKeyArea")
    conn.execute(TKEYAREA)
    conn.execute("CREATE VIEW vKeyArea AS SELECT k.*, p.name FROM tKeyArea k "
                 "JOIN tPiece p ON k.piece = p.ID")
    conn.commit()
