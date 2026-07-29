"""DB-IO shell for the canonical-corpus build (A008 imperative edge).

The build is from-scratch: ``create_db`` refuses an existing target and clears WAL
sidecars first -- the #0200 lesson (a WAL database is the main file PLUS its ``-wal``;
a stale sidecar beside the target is applied to whatever lands at that path next).
canonical.db is kept in rollback-journal mode throughout, so the stale-WAL
configuration cannot arise at all: a killed build leaves a self-healing ``-journal``,
never a ``-wal`` that rewrites a later copy.

``ran_at`` is always INJECTED by the caller (the runner passes the wall clock, tests
pass a fixed string): the S11 byte-identical re-load gate covers every table, so no
module below the runner may read a clock (A008).
"""
from __future__ import annotations

import os
import sqlite3

_SIDECARS = ("", "-wal", "-shm", "-journal")


def create_db(db_path: str) -> sqlite3.Connection:
    """Create a fresh canonical DB at ``db_path``; refuses to overwrite an existing one."""
    assert not os.path.exists(db_path), (
        f"target already exists: {db_path!r}. The canonical corpus is built from "
        f"scratch (spec S0); delete the file and its sidecars, then re-run."
    )
    for suffix in _SIDECARS[1:]:
        stale = db_path + suffix
        if os.path.exists(stale):
            os.remove(stale)
    return connect(db_path=db_path)


def connect(db_path: str) -> sqlite3.Connection:
    """Open read-write with FK enforcement and a generous busy timeout."""
    conn = sqlite3.connect(db_path, timeout=60)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 60000")
    return conn


def connect_ro(db_path: str) -> sqlite3.Connection:
    """Open strictly read-only (URI mode) -- the only legal open for certify reads."""
    assert os.path.isfile(db_path), f"database not found: {db_path!r}"
    uri = "file:" + db_path.replace("\\", "/") + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def window_notes(conn: sqlite3.Connection, *, source_id: int, tick_lo: int,
                 tick_hi: int) -> list[sqlite3.Row]:
    """The notes an encoding's half-open tick window contains (spec S2/S10.2).

    One shared join shape (A007): membership is tick_lo <= onset_tick < tick_hi over
    the SOURCE's tracks; junk notes are included (junk_notes is the marked subset).

    junk_reason and release_doubt are sparse relations, not columns (schema S7), and
    are LEFT JOINed back here so every consumer keeps the row shape it always read.
    The decomposition removed 7.7M meaningless NULLs from storage; it was never meant
    to reach the callers.
    """
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    return cur.execute(
        "SELECT n.*, j.reason AS junk_reason, d.doubt AS release_doubt "
        "FROM tNote n JOIN tTrack t ON n.track = t.ID "
        "LEFT JOIN tNoteJunk j ON j.note = n.ID "
        "LEFT JOIN tNoteReleaseDoubt d ON d.note = n.ID "
        "WHERE t.source = ? AND n.onset_tick >= ? AND n.onset_tick < ? "
        "ORDER BY n.ID",
        (source_id, tick_lo, tick_hi)).fetchall()


def mint_derivation(conn: sqlite3.Connection, pass_name: str, version: str,
                    ran_at: str) -> int:
    """One tDerivation row per (pass, version); re-running the same pass reuses it."""
    assert pass_name and version and ran_at, (
        f"a derivation stamp needs pass, version and ran_at, got "
        f"({pass_name!r}, {version!r}, {ran_at!r})"
    )
    conn.execute(
        "INSERT OR IGNORE INTO tDerivation (pass, version, ran_at) VALUES (?, ?, ?)",
        (pass_name, version, ran_at))
    row = conn.execute(
        "SELECT ID FROM tDerivation WHERE pass = ? AND version = ?",
        (pass_name, version)).fetchone()
    return int(row[0])
