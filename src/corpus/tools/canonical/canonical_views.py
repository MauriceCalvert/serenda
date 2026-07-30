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

from corpus.tools.canonical.canonical_constants import DURATION_DOUBT_MAX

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
       e.tracks          AS tracks,
       e.notes           AS notes,
       {_EFFECTIVE.format(table="tTimeSignature", col="num")} AS time_num,
       {_EFFECTIVE.format(table="tTimeSignature", col="den")} AS time_den,
       {_EFFECTIVE.format(table="tTempo", col="usec_per_quarter")} AS tempo_usec,
       {_EFFECTIVE.format(table="tKeySignature", col="key")} AS key_sig,
       e.canonical_reason AS canonical_reason,
       e.duration_doubt   AS duration_doubt,
       CASE WHEN e.duration_doubt IS NULL OR e.notes = 0 THEN NULL
            ELSE e.duration_doubt * 1.0 / e.notes END AS duration_doubt_ratio,
       CASE WHEN e.duration_doubt IS NULL OR e.notes = 0 THEN NULL
            WHEN e.duration_doubt * 1.0 / e.notes > {DURATION_DOUBT_MAX} THEN 1
            ELSE 0 END AS duration_over_budget
FROM tMovement m
JOIN tWork w     ON m.work = w.ID
JOIN tEncoding e ON e.movement = m.ID AND e.is_canonical = 1
JOIN tSource s   ON e.source = s.ID
"""

# The strict reading (operator ruling D10): the corpus KEEPS its IOI durations, and
# whoever wants the withholding semantics gets them here rather than from a second
# build. Spec S1.1 -- "clean is a named selection, not a smaller copy" -- is the whole
# argument: a fork at column level is still a fork.
#
# EACH VIEW WITHHOLDS AT ITS OWN LEVEL (2026-07-29). vNoteStrict formerly withheld a
# note's Duration when its ENCODING's aggregate doubt exceeded the budget, which was
# wrong in both directions at once: it withheld 703,233 durations the corpus itself
# stamps durationDoubt = 0, and it served 8,193 that it stamps 1. Aggregate and
# per-note are different questions; using the aggregate to answer the per-note one
# made the stamped flag dead weight. vNoteStrict now withholds exactly the flagged
# notes, vMovementStrict still selects whole movements on duration_over_budget, and
# vNoteStrict carries that same flag as a column so the doubly-strict reading is a
# WHERE clause rather than a second view.
VMOVEMENT_STRICT_DDL = """
CREATE VIEW vMovementStrict AS
SELECT * FROM vMovement WHERE duration_over_budget = 0
"""

VNOTE_STRICT_DDL = f"""
CREATE VIEW vNoteStrict AS
SELECT n.ID            AS ID,
       e.movement      AS movement,
       e.ID            AS encoding,
       n.track         AS track,
       n.midiNote      AS midiNote,
       n.channel       AS channel,
       n.velocity      AS velocity,
       n.onset_tick    AS onset_tick,
       n.release_tick  AS release_tick,
       n.rawOffset     AS rawOffset,
       n.Offset        AS Offset,
       CASE WHEN n.durationDoubt = 1 THEN NULL ELSE n.Duration END AS Duration,
       n.bar           AS bar,
       n.beat          AS beat,
       n.durationDoubt AS durationDoubt,
       CASE WHEN e.duration_doubt IS NULL OR e.notes = 0 THEN NULL
            WHEN e.duration_doubt * 1.0 / e.notes > {DURATION_DOUBT_MAX} THEN 1
            ELSE 0 END AS duration_over_budget,
       j.reason        AS junk_reason,
       d.doubt         AS release_doubt
FROM tEncoding e
JOIN tTrack t ON t.source = e.source
JOIN tNote n  ON n.track = t.ID
             AND n.onset_tick >= e.tick_lo AND n.onset_tick < e.tick_hi
LEFT JOIN tNoteJunk j          ON j.note = n.ID
LEFT JOIN tNoteReleaseDoubt d  ON d.note = n.ID
WHERE e.is_canonical = 1
"""

_VIEWS = (("vMovement", VMOVEMENT_DDL), ("vMovementStrict", VMOVEMENT_STRICT_DDL),
          ("vNoteStrict", VNOTE_STRICT_DDL))


def ensure_vmovement(conn: sqlite3.Connection) -> None:
    """(Re)create every view; refuses a DB carrying the poisoned vPiece name."""
    poisoned = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name = 'vPiece'").fetchone()[0]
    assert poisoned == 0, (
        "this database exposes a view named vPiece -- that name is POISONED in the "
        "canonical corpus (spec S12: stale legacy readers must fail loudly). Someone "
        "swept a legacy view in; drop it and find the tool that wrote it."
    )
    for name, _ in reversed(_VIEWS):
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for _, ddl in _VIEWS:
        conn.execute(ddl)
