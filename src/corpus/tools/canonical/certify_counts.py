"""Invariant 12 -- COUNT CROSSCHECKS: every stored number recomputed from its source.

A denormalised count is a claim about other rows. Until something recomputes it, it is
only a claim -- and `tEncoding` carries eleven of them. Invariant 2 already recounts
`notes` and invariant 9 the junk budget; this closes the rest, plus the cardinalities
that tie whole tables together and the referential edges SQLite only enforces while
`foreign_keys = ON` was set by whoever last wrote.

Every check here recomputes from the GIVEN rows, never from another derived number:
comparing two derived values agrees whenever both are wrong the same way.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_dbio import window_notes
from corpus.tools.canonical.certify_types import Violation

# The window-derived counts on tEncoding, each recomputed from the notes themselves.
# `tracks` is the ACTUATOR count and `channels` the VOICE-INTENT count -- different
# questions, so both are recounted (S4; operator ruling 2026-07-29).
# `nonbinary_durations` is phase 5's binary-ladder measure, not a plain count, so it
# is out of scope here and stays gated by invariant 11's domain rule.
_WINDOW_COUNTS = ("tracks", "channels", "notes", "junk_notes", "duration_doubt")


def check_counts(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    found = _check_encoding_counts(conn)
    found += _check_cardinalities(conn)
    found += _check_orphans(conn)
    return found, [f"count crosschecks: {_scalar(conn, 'SELECT COUNT(*) FROM tEncoding')} "
                   f"encodings recounted on {len(_WINDOW_COUNTS)} columns; "
                   f"{len(_foreign_keys(conn))} foreign-key edges walked"]


def _check_encoding_counts(conn: sqlite3.Connection) -> list[Violation]:
    """Recount every stored window count. Rows are read BY NAME: a positional read
    against a parallel column tuple silently mis-pairs the moment a column is added,
    which is the exact drift this invariant exists to catch."""
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    found: list[Violation] = []
    columns = ", ".join(_WINDOW_COUNTS)
    for enc in cur.execute(
            f"SELECT ID, source, tick_lo, tick_hi, {columns} "
            f"FROM tEncoding ORDER BY ID").fetchall():
        rows = window_notes(conn, source_id=int(enc["source"]),
                            tick_lo=int(enc["tick_lo"]), tick_hi=int(enc["tick_hi"]))
        actual = {
            "notes": len(rows),
            "tracks": len({int(r["track"]) for r in rows}),
            "channels": len({int(r["channel"]) for r in rows}),
            "junk_notes": sum(1 for r in rows if r["junk_reason"] is not None),
            "duration_doubt": sum(1 for r in rows if r["durationDoubt"] == 1),
        }
        for column in _WINDOW_COUNTS:
            stored = enc[column]
            if stored is None:
                continue
            if int(stored) != actual[column]:
                found.append(Violation(
                    invariant=12, subject=f"encoding {enc['ID']}", message=(
                        f"stores {column} = {stored} but its window holds "
                        f"{actual[column]} -- a denormalised count that disagrees "
                        f"with the rows it summarises")))
    return found


def _check_cardinalities(conn: sqlite3.Connection) -> list[Violation]:
    """Whole-table totals that must agree by construction."""
    checks = (
        ("tSegmentReject rows vs sources with no encoding",
         "SELECT COUNT(*) FROM tSegmentReject",
         "SELECT COUNT(*) FROM tSource s WHERE NOT EXISTS "
         "(SELECT 1 FROM tEncoding e WHERE e.source = s.ID)"),
        ("tNoteJunk rows vs notes bearing a junk reason",
         "SELECT COUNT(*) FROM tNoteJunk",
         "SELECT COUNT(DISTINCT note) FROM tNoteJunk"),
        ("tMovement rows vs movements holding an encoding",
         "SELECT COUNT(*) FROM tMovement",
         "SELECT COUNT(DISTINCT movement) FROM tEncoding"),
        ("canonical encodings vs movements with a canonical",
         "SELECT COUNT(*) FROM tEncoding WHERE is_canonical = 1",
         "SELECT COUNT(DISTINCT movement) FROM tEncoding WHERE is_canonical = 1"),
    )
    found = []
    for label, left, right in checks:
        a, b = _scalar(conn, left), _scalar(conn, right)
        if a != b:
            found.append(Violation(invariant=12, subject=label, message=(
                f"{a} vs {b} -- these are the same population counted two ways and "
                f"must agree")))
    return found


def _check_orphans(conn: sqlite3.Connection) -> list[Violation]:
    """Walk every declared foreign key. PRAGMA foreign_keys is a per-connection
    setting, so a row written while it was off leaves a dangling reference that no
    later open will notice; only a scan finds it."""
    found = []
    for table, column, parent, parent_key in _foreign_keys(conn):
        dangling = _scalar(conn, (
            f'SELECT COUNT(*) FROM "{table}" c LEFT JOIN "{parent}" p '
            f'ON p."{parent_key}" = c."{column}" '
            f'WHERE c."{column}" IS NOT NULL AND p."{parent_key}" IS NULL'))
        if dangling:
            found.append(Violation(invariant=12, subject=f"{table}.{column}", message=(
                f"has {dangling} row(s) referencing a {parent}.{parent_key} that does "
                f"not exist")))
    return found


def _foreign_keys(conn: sqlite3.Connection) -> list[tuple[str, str, str, str]]:
    edges = []
    for (table,) in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"):
        for fk in conn.execute(f"PRAGMA foreign_key_list({table})"):
            edges.append((str(table), str(fk[3]), str(fk[2]), str(fk[4] or "ID")))
    return edges


def _scalar(conn: sqlite3.Connection, sql: str) -> int:
    return int(conn.execute(sql).fetchone()[0])
