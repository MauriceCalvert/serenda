"""Tier-2 classification schema (spec T6). One dated-snapshot row per piece keyed to
``tPiece.ID`` -- never mutate tNote. Per-axis confidences are kept alongside the overall
(min) ``confidence`` so the verify tail can target the weakest axis. ``rebuild_piececlass``
is idempotent."""
from __future__ import annotations

import sqlite3

TPIECECLASS: str = (
    "CREATE TABLE tPieceClass ("
    "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, form_type TEXT, form_conf REAL, "
    "idiom TEXT, idiom_conf REAL, texture TEXT, texture_conf REAL, confidence REAL, "
    "method TEXT, run_date TEXT)")


def rebuild_piececlass(conn: sqlite3.Connection) -> None:
    conn.execute("DROP VIEW IF EXISTS vPieceClass")
    conn.execute("DROP TABLE IF EXISTS tPieceClass")
    conn.execute(TPIECECLASS)
    conn.execute("CREATE VIEW vPieceClass AS SELECT c.*, p.name, "
                 "(SELECT value FROM tMeta WHERE piece = c.piece AND type = 'occasion') AS occasion "
                 "FROM tPieceClass c JOIN tPiece p ON c.piece = p.ID")
    conn.commit()
