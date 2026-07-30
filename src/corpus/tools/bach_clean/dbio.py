"""DB-IO shell for the bach_clean pipeline (A008 imperative edge).

The pipeline is *copy-then-transform*: ``copy_source`` clones the pristine ``bach.db``
to a fresh ``bach_clean.db`` (the source is never mutated -- re-runnable, spec S7),
then the phase modules DELETE/UPDATE/INSERT on the copy. ``add_columns`` adds the two
new scalar fields (``tPiece.name``, ``tNote.voice``) -- both TEXT/nullable, legal on
the STRICT tables. Foreign keys are enabled so a piece DELETE cascades to its tracks,
notes and meta.

BOTH databases are ``journal_mode=wal``, and that governs how the clone is made (#0200).
A WAL database is the main file PLUS its ``-wal``, so a file-level copy is wrong in both
directions: it does not read the source's WAL, and -- far worse -- it leaves the previous
target's ``-wal`` in place for SQLite to apply to the newly-copied file it does not
belong to. That is not a hypothetical: it produced a `bach_clean.db` holding 1282 pieces,
neither the clean build's 882 nor `bach.db`'s 1883, but a torn hybrid of both.
``copy_source`` therefore clones through SQLite's own backup API and clears the target's
sidecars first.
"""
from __future__ import annotations

import os
import sqlite3

# A WAL database is three files. Deleting only the first leaves the other two to be
# applied to whatever lands at that path next.
_SIDECARS = ("", "-wal", "-shm")


def copy_source(src_path: str, dst_path: str) -> None:
    """Clone the pristine source DB to the clean-DB path (overwriting any prior copy).

    Uses the SQLite backup API rather than a file copy, so the source is read THROUGH
    SQLite (its own WAL included) and the destination is written as a coherent database.
    The source is opened read-only: opening it read-write would checkpoint its WAL, which
    is a mutation of the pristine corpus this function exists to avoid.
    """
    assert os.path.isfile(src_path), f"source DB not found: {src_path!r}"
    for suffix in _SIDECARS:
        stale = dst_path + suffix
        if os.path.exists(stale):
            os.remove(stale)
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    dst = sqlite3.connect(dst_path)
    src.backup(dst)
    dst.close()
    src.close()
    _assert_clone_sane(src_path, dst_path)


def _assert_clone_sane(src_path: str, dst_path: str) -> None:
    """Fail AT phase 0 if the clone is not a faithful copy, rather than deep in phase 1.

    The stale-WAL corruption of #0200 surfaced as ``database disk image is malformed``
    inside ``p1_identity``, three call levels from the cause. Checking here costs one
    scan and names the real fault.
    """
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    dst = sqlite3.connect(f"file:{dst_path}?mode=ro", uri=True)
    integrity = dst.execute("PRAGMA integrity_check").fetchone()[0]
    src_pieces = src.execute("SELECT COUNT(*) FROM tPiece").fetchone()[0]
    dst_pieces = dst.execute("SELECT COUNT(*) FROM tPiece").fetchone()[0]
    src.close()
    dst.close()
    assert integrity == "ok", (
        f"the fresh clone at {dst_path!r} fails integrity_check ({integrity!r}). A stale "
        f"'-wal'/'-shm' beside the target is the usual cause -- delete {dst_path}-wal and "
        f"{dst_path}-shm and re-run."
    )
    assert src_pieces == dst_pieces, (
        f"clone has {dst_pieces} pieces, source {src_path!r} has {src_pieces}. The copy is "
        f"not faithful, so every later phase would run on the wrong corpus."
    )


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
