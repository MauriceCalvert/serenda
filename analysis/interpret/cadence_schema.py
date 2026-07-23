"""Tier-2 cadence + section schema (spec T4). Dated snapshots keyed to ``tPiece.ID``
(never mutate tNote); method/confidence/run_date. Every piece gets exactly one
``is_final`` cadence row -- ``type='unknown'`` when no close is recognised, so the D017
faithfulness gate can flag it. ``rebuild_cadence`` is idempotent."""
from __future__ import annotations

import sqlite3

TCADENCE: str = (
    "CREATE TABLE tCadence ("
    "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, bar INTEGER, onset REAL, "
    "type TEXT, strength INTEGER, is_final INTEGER, key TEXT, method TEXT, "
    "confidence REAL, run_date TEXT)")

TSECTION: str = (
    "CREATE TABLE tSection ("
    "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, phase TEXT, bar_lo INTEGER, "
    "bar_hi INTEGER, kind TEXT, method TEXT, confidence REAL, run_date TEXT)")


def rebuild_cadence(conn: sqlite3.Connection) -> None:
    conn.execute("DROP VIEW IF EXISTS vCadence")
    conn.execute("DROP VIEW IF EXISTS vSection")
    conn.execute("DROP TABLE IF EXISTS tCadence")
    conn.execute("DROP TABLE IF EXISTS tSection")
    conn.execute(TCADENCE)
    conn.execute(TSECTION)
    conn.execute("CREATE VIEW vCadence AS SELECT c.*, p.name FROM tCadence c "
                 "JOIN tPiece p ON c.piece = p.ID")
    conn.execute("CREATE VIEW vSection AS SELECT s.*, p.name FROM tSection s "
                 "JOIN tPiece p ON s.piece = p.ID")
    conn.commit()
