"""Populate the authoritative per-change ``tTimeSignature`` from each piece's source MIDI
(``midi_meter`` + mido; #0189). The DB kept only the upstream extractor's FIRST time
signature -- the MIDI carries them all, with tick positions. This recreates the table with
an ``onset`` column and writes one row per metre change. When the MIDI is missing /
malformed / split (a ``::mvt`` sourceFile), it FALLS BACK to the single ``tMeta`` metre at
onset 0 and flags the piece ``bar_unreliable='fallback_meter'``. Part of Phase 6 (hygiene).
"""
from __future__ import annotations

import os
import sqlite3

from tools.bach_clean import midi_meter

_DEFAULT = (4, 4)


def rebuild_time_signature(conn: sqlite3.Connection) -> dict[str, int]:
    """Recreate + populate ``tTimeSignature`` per-change from MIDI; flag fallbacks. Counts."""
    conn.execute("DROP TABLE IF EXISTS tTimeSignature")
    conn.execute("CREATE TABLE tTimeSignature (id INTEGER PRIMARY KEY, piece INTEGER "
                 "NOT NULL, numerator INTEGER, denominator INTEGER, onset REAL)")
    report = {"midi_meter": 0, "fallback_meter": 0, "segments": 0}
    for pid, sf in conn.execute("SELECT ID, sourceFile FROM tPiece").fetchall():
        sigs = _midi_sigs(sf)
        if sigs:
            report["midi_meter"] += 1
        else:
            sigs = [(0.0, *_meta_meter(conn, pid))]
            report["fallback_meter"] += 1
            conn.execute("INSERT INTO tMeta (piece, type, value) VALUES "
                         "(?, 'bar_unreliable', 'fallback_meter')", (pid,))
        conn.executemany("INSERT INTO tTimeSignature (piece, numerator, denominator, onset) "
                         "VALUES (?,?,?,?)", [(pid, n, d, o) for o, n, d in sigs])
        report["segments"] += len(sigs)
    conn.commit()
    return report


def _midi_sigs(sf: str | None) -> list[tuple[float, int, int]] | None:
    """Per-change (onset, num, den) from the MIDI, or None for a missing/split (``::mvt``)
    file -- both fall back to the tMeta metre. A present-but-unparseable MIDI throws (all
    882 corpus files parse; a bad one is a source defect to fix, not to paper over). The
    opening metre is anchored to onset 0 so every note falls inside a segment."""
    if not sf or "::mvt" in sf or not os.path.isfile(sf):
        return None
    sigs = midi_meter.time_signatures(sf)
    if not sigs:
        return None
    if sigs[0][0] > 1e-9:
        sigs[0] = (0.0, sigs[0][1], sigs[0][2])
    return sigs


def _meta_meter(conn: sqlite3.Connection, pid: int) -> tuple[int, int]:
    meta = dict(conn.execute("SELECT type, value FROM tMeta WHERE piece = ? AND type IN "
                             "('timenum','timeden')", (pid,)).fetchall())
    num, den = meta.get("timenum"), meta.get("timeden")
    if num is None or den is None:
        return _DEFAULT
    return int(float(num)), int(float(den))
