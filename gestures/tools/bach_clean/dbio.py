"""DB-IO shell for the bach_clean pipeline (A008 imperative edge).

The pipeline is *copy-then-transform*: ``copy_source`` clones the pristine ``bach.db``
to a fresh ``bach_clean.db`` (the source is never mutated -- re-runnable, spec S7),
then the phase modules DELETE/UPDATE/INSERT on the copy. ``add_columns`` adds the two
new scalar fields (``tPiece.name``, ``tNote.voice``) -- both TEXT/nullable, legal on
the STRICT tables. Foreign keys are enabled so a piece DELETE cascades to its tracks,
notes and meta.
"""
from __future__ import annotations

import os
import shutil
import sqlite3


def copy_source(src_path: str, dst_path: str) -> None:
    """Clone the pristine source DB to the clean-DB path (overwriting any prior copy)."""
    assert os.path.isfile(src_path), f"source DB not found: {src_path!r}"
    if os.path.exists(dst_path):
        os.remove(dst_path)
    shutil.copyfile(src_path, dst_path)


def connect(db_path: str) -> sqlite3.Connection:
    """Open a clean-DB connection with FK cascade + a generous busy timeout."""
    conn = sqlite3.connect(db_path, timeout=60)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 60000")
    return conn


def add_columns(conn: sqlite3.Connection) -> None:
    """Add ``tPiece.name``, ``tNote.voice`` and ``tNote.durationDoubt`` (idempotent).

    ``durationDoubt`` is the D9 per-note marker: 1 where the recovered ``Duration`` is a guess
    that did not check out, else 0. It is NULL on any piece left on the binary ladder, which
    is the honest value -- no recovery was attempted, so there is nothing to vouch for.
    """
    if not _has_column(conn, "tPiece", "name"):
        conn.execute("ALTER TABLE tPiece ADD COLUMN name TEXT")
    if not _has_column(conn, "tNote", "voice"):
        conn.execute("ALTER TABLE tNote ADD COLUMN voice TEXT")
    if not _has_column(conn, "tNote", "durationDoubt"):
        conn.execute("ALTER TABLE tNote ADD COLUMN durationDoubt INTEGER")


def _has_column(conn: sqlite3.Connection, table: str, col: str) -> bool:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == col for r in rows)


def genre_stems(genres_dir: str) -> frozenset[str]:
    """The composer's occasion axis: ``data/genres/*.yaml`` stems (spec S3)."""
    assert os.path.isdir(genres_dir), f"genres dir not found: {genres_dir!r}"
    return frozenset(os.path.splitext(f)[0] for f in os.listdir(genres_dir)
                     if f.endswith(".yaml"))
