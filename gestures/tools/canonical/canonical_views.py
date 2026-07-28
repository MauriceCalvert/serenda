"""vMovement -- the canonical header/membership surface (spec S13).

One row per movement that HAS a canonical encoding, in piece-shaped columns; note
reads never go through views (S13: consumers join tNote/tTrack directly). The name
vPiece is POISONED in canonical.db (S12): any stale legacy reader must fail loudly on
a missing view rather than silently misjoin ids -- ``ensure_vmovement`` therefore
asserts the poisoned name is absent before touching anything.

Effective time-signature / tempo / key at tick_lo follow MIDI semantics: the row with
the greatest at_tick <= tick_lo wins, same-tick conflicts resolved by LAST in file
order = highest (track, seq) (spec S7 comment). NULL when the source carries no such
event at or before tick_lo -- never a default (S0).
"""
from __future__ import annotations

import sqlite3

_EFFECTIVE = """
    (SELECT x.{col} FROM {table} x JOIN tTrack xt ON x.track = xt.ID
     WHERE xt.source = e.source AND x.at_tick <= e.tick_lo
     ORDER BY x.at_tick DESC, x.track DESC, x.seq DESC LIMIT 1)"""

VMOVEMENT_DDL = f"""
CREATE VIEW vMovement AS
SELECT m.ID              AS ID,
       m.work            AS work,
       w.catalog         AS catalog,
       w.catalog_number  AS catalog_number,
       w.variant         AS variant,
       w.title           AS work_title,
       m.ordinal         AS ordinal,
       m.title           AS movement_title,
       s.path            AS sourceFile,
       e.tick_lo         AS tick_lo,
       e.tick_hi         AS tick_hi,
       e.voices          AS voices,
       e.tracks          AS tracks,
       e.notes           AS notes,
       {_EFFECTIVE.format(table="tTimeSignature", col="num")} AS time_num,
       {_EFFECTIVE.format(table="tTimeSignature", col="den")} AS time_den,
       {_EFFECTIVE.format(table="tTempo", col="usec_per_quarter")} AS tempo_usec,
       {_EFFECTIVE.format(table="tKeySignature", col="key")} AS key_sig,
       e.canonical_reason AS canonical_reason
FROM tMovement m
JOIN tWork w     ON m.work = w.ID
JOIN tEncoding e ON e.movement = m.ID AND e.is_canonical = 1
JOIN tSource s   ON e.source = s.ID
"""


def ensure_vmovement(conn: sqlite3.Connection) -> None:
    """(Re)create vMovement; refuses a DB carrying the poisoned vPiece name."""
    poisoned = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name = 'vPiece'").fetchone()[0]
    assert poisoned == 0, (
        "this database exposes a view named vPiece -- that name is POISONED in the "
        "canonical corpus (spec S12: stale legacy readers must fail loudly). Someone "
        "swept a legacy view in; drop it and find the tool that wrote it."
    )
    conn.execute("DROP VIEW IF EXISTS vMovement")
    conn.execute(VMOVEMENT_DDL)
