"""The read surface: vMovement, vMovementStrict, vNoteStrict.

These views are the SEAM. Everything downstream -- the decoration and interpretation
layers, the analysis harness -- reads movements and notes through them, so repointing
them onto the entity model is what lets those layers stop caring that a note used to
reach its file by two different paths.

What changed with the model, and why each is not a rename:

  * **No tick window.** A note's movement was a range predicate over `tEncoding`
    (`tick_lo <= onset_tick < tick_hi`) that every consumer reimplemented. It is now the
    foreign key `tNote.actuator -> tActuator.movement`, so the join is the join.
  * **`preferred` replaces `is_canonical`.** The verdict moved from the encoding to the
    movement (E14); the set it ranges over is the query `(work, ordinal)` (E18).
  * **`duration_doubt` is COMPUTED, not stored.** E14 keeps the verdict and drops the
    workings: the eight quality metrics were computed once, used once by selection, and
    read by nothing else. A ratio over rows the corpus already holds does not need a
    column, and a stored one can go stale against the notes it describes.
  * **No tempo.** Dropped entire (E13): 111,497 events, changing inside 82% of movements,
    with 988 instants where two tracks state different tempi at once. That is rubato
    painted in by a sequencer, the same species as control_change.
  * **`composer` is reachable.** That is what `tCatalog` is for -- the catalogue
    determines whose music it is, so "JSB only" is a join rather than a deletion.

canonical.db must NEVER expose a view named vPiece: the name is POISONED so a stale
legacy reader fails loudly on a missing view rather than silently misjoining ids.
`ensure_vmovement` asserts its absence before touching anything.

EACH VIEW WITHHOLDS AT ITS OWN LEVEL. vNoteStrict withholds exactly the notes stamped
`durationDoubt = 1`; vMovementStrict selects whole movements on `duration_over_budget`.
Aggregate and per-note are different questions, and using the aggregate to answer the
per-note one made the stamped flag dead weight.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_constants import DURATION_DOUBT_MAX

# A movement's notes, once, as a scalar subquery. Written here rather than inline three
# times so the join path has one definition (A007).
_NOTES_OF = """
    (SELECT COUNT(*) FROM tNote n JOIN tActuator a ON a.ID = n.actuator
     WHERE a.movement = m.ID)"""
_DOUBT_OF = """
    (SELECT COUNT(*) FROM tNote n JOIN tActuator a ON a.ID = n.actuator
     WHERE a.movement = m.ID AND n.durationDoubt = 1)"""

VMOVEMENT_DDL = f"""
CREATE VIEW vMovement AS
SELECT m.ID                AS ID,
       m.file              AS file,
       f.work              AS work,
       w.catalog           AS catalog,
       c.composer          AS composer_id,
       p.name              AS composer,
       w.catalog_number    AS catalog_number,
       w.title             AS work_title,
       w.genre             AS work_genre,
       w.section           AS section,
       m.ordinal           AS ordinal,
       m.ordinal_authority AS ordinal_authority,
       m.title             AS movement_title,
       m.title_authority   AS title_authority,
       m.genre             AS genre,
       f.path              AS sourceFile,
       f.source            AS collection,
       f.ppq               AS ppq,
       (SELECT COUNT(*) FROM tActuator a WHERE a.movement = m.ID) AS actuators,
       {_NOTES_OF}         AS notes,
       m.time_num          AS time_num,
       m.time_den          AS time_den,
       m.metre_authority   AS metre_authority,
       m.key_sig           AS key_sig,
       m.key               AS key,
       m.key_authority     AS key_authority,
       m.preference_reason AS preference_reason,
       {_DOUBT_OF}         AS duration_doubt,
       CASE WHEN {_NOTES_OF} = 0 THEN NULL
            ELSE {_DOUBT_OF} * 1.0 / {_NOTES_OF} END AS duration_doubt_ratio,
       CASE WHEN {_NOTES_OF} = 0 THEN NULL
            WHEN {_DOUBT_OF} * 1.0 / {_NOTES_OF} > {DURATION_DOUBT_MAX} THEN 1
            ELSE 0 END AS duration_over_budget
FROM tMovement m
JOIN tFile f     ON f.ID = m.file
JOIN tWork w     ON w.ID = f.work
JOIN tCatalog c  ON c.catalog = w.catalog
JOIN tComposer p ON p.ID = c.composer
WHERE m.preferred = 1
"""

VMOVEMENT_STRICT_DDL = """
CREATE VIEW vMovementStrict AS
SELECT * FROM vMovement WHERE duration_over_budget = 0
"""

VNOTE_STRICT_DDL = f"""
CREATE VIEW vNoteStrict AS
SELECT n.ID            AS ID,
       a.movement      AS movement,
       n.actuator      AS actuator,
       a.ordinal       AS actuator_ordinal,
       n.midiNote      AS midiNote,
       n.velocity      AS velocity,
       n.onset_tick    AS onset_tick,
       n.release_tick  AS release_tick,
       n.rawOffset     AS rawOffset,
       n.Offset        AS Offset,
       CASE WHEN n.durationDoubt = 1 THEN NULL ELSE n.Duration END AS Duration,
       n.bar           AS bar,
       n.beat          AS beat,
       n.durationDoubt AS durationDoubt,
       v.duration_over_budget AS duration_over_budget,
       j.reason        AS junk_reason,
       d.doubt         AS release_doubt
FROM tNote n
JOIN tActuator a              ON a.ID = n.actuator
JOIN vMovement v              ON v.ID = a.movement
LEFT JOIN tNoteJunk j         ON j.note = n.ID
LEFT JOIN tNoteReleaseDoubt d ON d.note = n.ID
"""

_VIEWS = (("vMovement", VMOVEMENT_DDL), ("vMovementStrict", VMOVEMENT_STRICT_DDL),
          ("vNoteStrict", VNOTE_STRICT_DDL))


def ensure_vmovement(conn: sqlite3.Connection) -> None:
    """(Re)create every view; refuses a DB carrying the poisoned vPiece name."""
    poisoned = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name = 'vPiece'").fetchone()[0]
    assert poisoned == 0, (
        "this database exposes a view named vPiece -- that name is POISONED in the "
        "canonical corpus, so a stale legacy reader fails loudly instead of misjoining "
        "ids. Someone swept a legacy view in; drop it and find the tool that wrote it."
    )
    for name, _ in reversed(_VIEWS):
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for _, ddl in _VIEWS:
        conn.execute(ddl)
