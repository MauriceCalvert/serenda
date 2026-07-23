"""Phase 6 -- Hygiene, meta, views (spec S5). Populate ``tTimeSignature`` from the
derived meter, set ``keypitch``/``keymode`` from the catalogue-authoritative key, scrub
the corrupt upstream ``tNote.bar`` (rebar from Offset + metre; flag metre-suspect pieces
-- #0155), drop the dead ``optimalquantiser`` meta, and rebuild ``vNote``/``vPiece``
(quantise-error machinery stripped) plus the new ``vWork``.
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import rebar
from tools.bach_clean.views import VNOTE, VPIECE, VWORK

_DEFAULT_NUM, _DEFAULT_DEN = 4, 4      # fallback meter for a piece missing timenum/den


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Returns {'meters','default_meter','keys_set','rebarred','flagged_metre','notes_fixed'}."""
    conn.execute("DELETE FROM tMeta WHERE type = 'optimalquantiser'")
    report = {"meters": 0, "default_meter": 0, "keys_set": 0}
    _set_keys(conn, report)
    _populate_time_signature(conn, report)
    report.update(rebar.run(conn))                  # scrub tNote.bar (needs tTimeSignature)
    for name in ("vNote", "vPiece", "vWork"):
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for ddl in (VNOTE, VPIECE, VWORK):
        conn.execute(ddl)
    conn.commit()
    return report


def _set_keys(conn: sqlite3.Connection, report: dict[str, int]) -> None:
    """Overwrite keypitch/keymode from the authoritative key (``C(sharp) Minor`` ->
    keypitch ``C#`` (internal ASCII sharp default), keymode ``minor``)."""
    for pid, authkey in conn.execute("SELECT piece, value FROM tMeta WHERE type = 'authkey'"):
        tonic, _, mode = str(authkey).partition(" ")
        keypitch = tonic.replace(chr(0x266F), "#").replace(chr(0x266D), "b")
        _upsert_meta(conn, pid, "keypitch", keypitch)
        _upsert_meta(conn, pid, "keymode", mode.lower())
        report["keys_set"] += 1


def _populate_time_signature(conn: sqlite3.Connection, report: dict[str, int]) -> None:
    """One tTimeSignature row per piece, from its timenum/timeden meta (4/4 fallback)."""
    conn.execute("DELETE FROM tTimeSignature")
    for (pid,) in conn.execute("SELECT ID FROM tPiece"):
        num = _meta_int(conn, pid, "timenum")
        den = _meta_int(conn, pid, "timeden")
        if num is None or den is None:
            num, den = _DEFAULT_NUM, _DEFAULT_DEN
            report["default_meter"] += 1
        conn.execute("INSERT INTO tTimeSignature (piece, numerator, denominator) VALUES (?,?,?)",
                     (pid, num, den))
        report["meters"] += 1


def _meta_int(conn: sqlite3.Connection, pid: int, typ: str) -> int | None:
    row = conn.execute("SELECT value FROM tMeta WHERE piece = ? AND type = ? LIMIT 1",
                       (pid, typ)).fetchone()
    if row is None or row[0] is None:
        return None
    return int(float(row[0]))


def _upsert_meta(conn: sqlite3.Connection, pid: int, typ: str, value: str) -> None:
    cur = conn.execute("UPDATE tMeta SET value = ? WHERE piece = ? AND type = ?",
                       (value, pid, typ))
    if cur.rowcount == 0:
        conn.execute("INSERT INTO tMeta (piece, type, value) VALUES (?, ?, ?)", (pid, typ, value))
