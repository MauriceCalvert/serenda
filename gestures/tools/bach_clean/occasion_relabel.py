"""Relabel ``occasion='suite'`` pieces to their actual dance movement, read from the source
MIDI track name (#0192). A suite is an assembly, not a movement -- but the corpus 'suite'
pieces are per-movement files whose MIDI track name carries ``<Allemande>`` etc.; the
occasion oracle mistakenly read the work title. This normalises the movement to an occasion
token and rebuilds the piece name. Part of Phase 6 (hygiene).
"""
from __future__ import annotations

import os
import sqlite3

from tools.bach_clean import identity, midi_meter

# a MIDI movement label (lower-cased, prefix-matched) -> occasion token.
_DANCE: dict[str, str] = {
    "allemande": "allemande", "courante": "courante", "corrente": "courante",
    "sarabande": "sarabande", "gigue": "gigue", "gavotte": "gavotte", "bourree": "bourree",
    "menuet": "minuet", "minuet": "minuet", "polonaise": "polonaise", "loure": "loure",
    "anglaise": "anglaise", "passepied": "passepied", "aria": "aria", "air": "air",
    "prelude": "prelude", "rondeau": "rondeau", "capriccio": "capriccio"}


def relabel_suites(conn: sqlite3.Connection) -> dict[str, int]:
    """Retag 'suite' pieces to their dance movement from the MIDI. Returns counts."""
    report = {"relabelled": 0}
    for pid, sf in conn.execute(
            "SELECT p.ID, p.sourceFile FROM tPiece p JOIN tMeta m ON m.piece = p.ID "
            "AND m.type = 'occasion' AND m.value = 'suite'").fetchall():
        dance = _dance(sf)
        if dance is None:
            continue
        conn.execute("UPDATE tMeta SET value = ? WHERE piece = ? AND type = 'occasion'",
                     (dance, pid))
        _rename(conn, pid, dance)
        report["relabelled"] += 1
    conn.commit()
    return report


def _dance(sf: str | None) -> str | None:
    if not sf or not os.path.isfile(sf):
        return None
    mv = midi_meter.movement(sf)
    if mv is None:
        return None
    low = mv.lower()
    for key, occ in _DANCE.items():
        if low.startswith(key):
            return occ
    return None


def _rename(conn: sqlite3.Connection, pid: int, occasion: str) -> None:
    meta = dict(conn.execute("SELECT type, value FROM tMeta WHERE piece = ? AND type IN "
                             "('bwv','authkey')", (pid,)).fetchall())
    bwv, authkey = meta.get("bwv"), meta.get("authkey")
    if bwv is not None and authkey is not None:
        conn.execute("UPDATE tPiece SET name = ? WHERE ID = ?",
                     (identity.build_name(bwv, occasion, authkey), pid))
