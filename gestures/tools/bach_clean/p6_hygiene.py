"""Phase 6 -- Hygiene, meta, views (spec S5). Set ``keypitch``/``keymode`` from the
catalogue-authoritative key; populate the authoritative per-change ``tTimeSignature`` from
the source MIDI and relabel suite movements (#0189/#0192); flag the pieces whose source
timing was played in rather than sequenced (``timing_unreliable``); requantise
``Offset``/``Duration`` from the raw rationals; rebar ``tNote.bar`` and ``tNote.beat``
segment-aware (#0155, #0194);
drop the dead ``optimalquantiser`` meta; and rebuild ``vNote``/``vPiece`` (quantise-error
machinery stripped) plus the new ``vWork``.

Order inside the phase is a chain, not a list (requantisation spec S5.4): ``midi_populate``
establishes the authoritative metre; ``provenance`` measures the raw timing axis and decides
the skip set; ``requantise`` rewrites ``Offset``/``Duration`` and must follow both; ``rebar``
derives ``bar`` and ``beat`` from the FINAL ``Offset`` and so must run last, which repairs
both for free and keeps one source of truth for those columns.
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import (
    durations, midi_populate, occasion_relabel, provenance, rebar, requantise)
from tools.bach_clean.views import VNOTE, VPIECE, VWORK


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Returns hygiene counts (keys, MIDI/fallback metres, relabels, rebar)."""
    conn.execute("DELETE FROM tMeta WHERE type = 'optimalquantiser'")
    report = {"keys_set": 0}
    _set_keys(conn, report)
    report.update(midi_populate.rebuild_time_signature(conn))   # per-change tTimeSignature
    report.update(occasion_relabel.relabel_suites(conn))        # suite -> dance movement
    report.update(provenance.run(conn))                         # timing_unreliable flag
    report.update(requantise.run(conn))                         # true Offset from rawOffset
    report.update(durations.run(conn))                          # score Duration from onsets
    report.update(rebar.run(conn))                              # segment-aware tNote.bar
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


def _upsert_meta(conn: sqlite3.Connection, pid: int, typ: str, value: str) -> None:
    cur = conn.execute("UPDATE tMeta SET value = ? WHERE piece = ? AND type = ?",
                       (value, pid, typ))
    if cur.rowcount == 0:
        conn.execute("INSERT INTO tMeta (piece, type, value) VALUES (?, ?, ?)", (pid, typ, value))
