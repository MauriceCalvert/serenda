"""Load a composer REGION -- the gesture vectors of its two-voice pieces (D1).

A per-composer corpus DB IS one composer's region (the "analysis on the DB" ruling). Each
two-voice piece is reduced to the 29-d gesture vector in its tonic; pieces that are not a
clean two-voice texture are dropped by the reduction itself.

TWO SCHEMAS, ONE DISPATCH (spec S13). The other composers' DBs are legacy and live; Bach is
`canonical.db`, which has neither `vPiece.Tracks` nor `vPiece.InferPitch`. Both are replaced,
and both replacements are better than what they replace:

  * `Tracks == 2` -> a PREFERRED movement with exactly two tActuator rows. The actuator
    (operator ruling 2026-07-29); `tracks` is kept for posterity and is never a selection key.
    Selecting on it was how a 2-line keyboard movement written as one type-0 track got missed
    and a 2-track orchestral tutti got included.
  * `InferPitch` -> the CATALOGUE key (`tWork.work_key`, via the Tier-1 `decorate_key.parse_key`),
    falling back to the Tier-2 detected opening key area. `InferPitch` was measured unreliable,
    and this is the same ruling the decoration layer already implements: a named work's home key
    is an external fact, not a judgement. A movement for which neither states a key is DROPPED,
    exactly as an unreadable `InferPitch` dropped a piece -- a gesture vector is measured
    relative to a tonic, so a guessed tonic rotates every histogram in it.

Notes load in ONE bulk query, NOT the per-piece reader: that runs a windowed query per piece
(~7s each on the unindexed legacy DBs -- an hour per region). The feature reduction groups by
line and onset itself, so this read is order-agnostic. Read-only; nothing here writes the DB.
"""

import random
import sqlite3

from analysis.io.corpus_reader import Row, open_ro
from analysis.io.corpus_provenance import is_canonical_schema
from analysis.gesture.gesture_features import feature_vector
from corpus.tools.canonical.decorate_key import parse_key

# Legacy `vPiece.InferPitch` is a sharp pitch-class name (confirmed on bach.db: C..B, no
# flats), so a 12-entry map is exhaustive; an unknown value skips the piece.
_PITCH_CLASS: dict[str, int] = {
    "C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5,
    "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11,
}
_TWO_VOICE: int = 2
_LEGACY_NOTES_SQL: str = (
    "SELECT t.piece, n.Offset, n.midiNote, n.Duration, n.track, n.bar, n.beat "
    "FROM tNote n JOIN tTrack t ON n.track = t.ID "
    "WHERE t.piece IN (SELECT ID FROM vPiece WHERE Tracks = ?)"
)
# The canonical two-actuator slice: PREFERRED movements carrying exactly two actuators.
# Junk notes are excluded (a note marked as one that should not sound is not a line), and
# `Row.track` carries the ACTUATOR -- the given read unit, not a voice.
#
# `e.channels = ?` became a COUNT over tActuator, and that is a correction rather than a
# translation. The old column counted distinct MIDI channels; actuator identity is the
# `(track, channel)` PAIR (E6), and a channel-only rule fuses lines the file kept apart in
# 114 movements. This slice therefore now means what its name always claimed.
_TWO_ACTUATOR = (
    "SELECT m.ID AS movement FROM tMovement m WHERE m.preferred = 1 AND ? = "
    "(SELECT COUNT(*) FROM tActuator a WHERE a.movement = m.ID)"
)
_CANONICAL_MOVEMENTS: str = _TWO_ACTUATOR
_CANONICAL_NOTES_SQL: str = (
    "SELECT a.movement, n.rawOffset, n.midiNote, n.Duration, "
    "       n.actuator, n.bar, n.beat "
    "FROM tNote n "
    "JOIN tActuator a ON a.ID = n.actuator "
    "JOIN tMovement m ON m.ID = a.movement "
    "LEFT JOIN tNoteJunk j ON j.note = n.ID "
    "WHERE m.preferred = 1 AND j.note IS NULL "
    "AND ? = (SELECT COUNT(*) FROM tActuator x WHERE x.movement = m.ID) "
    # A gesture vector's rhythm histogram is METRE-RELATIVE (it bins each note against its beat
    # position), so a movement whose metre the corpus refused has no gesture profile -- bar and
    # beat are NULL for all of its notes. Excluding them here drops those movements whole, since
    # the withholding is per movement (invariant 13), and the reduction then declines them for
    # having no two lines. Better than the alternatives: defaulting the metre is the S0 sin, and
    # passing a NULL beat through crashed `rhythm_histogram` outright.
    "AND n.bar IS NOT NULL AND n.beat IS NOT NULL"
)
# The catalogue key first (Tier 1: an external fact), then the Tier-2 detected opening area. A
# movement with neither is absent from the result and is therefore dropped.
_CANONICAL_TONICS: str = (
    "SELECT m.ID, w.work_key FROM tMovement m "
    "JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work "
    "WHERE m.preferred = 1 AND ? = "
    "(SELECT COUNT(*) FROM tActuator a WHERE a.movement = m.ID)"
)
_DETECTED_TONICS: str = (
    "SELECT movement, key FROM tKeyArea WHERE bar_lo = "
    "(SELECT MIN(k.bar_lo) FROM tKeyArea k WHERE k.movement = tKeyArea.movement)"
)


def restrict(sql: str, *, column: str, movements: tuple[int, ...] | None) -> str:
    """Narrow a whole-corpus query to a selected set of units, or leave it whole.

    `None` means the whole corpus -- the ruler compares two composers' entire regions, so
    that is a real caller and not merely a default. A tuple means a SLICE, and it must not
    be empty: an empty restriction would silently mine nothing and report success, which is
    the failure this exists to stop.

    The ids are INTERPOLATED rather than bound because a slice may hold more units than
    SQLite's variable limit, and `int()` is the guard that makes that safe -- there is no
    string here to inject. `column` is a literal fixed in this module, never a caller's.
    """
    if movements is None:
        return sql
    assert movements, (
        "restrict: an EMPTY movement set was passed. None means 'the whole corpus'; an "
        "empty tuple means 'nothing', which would mine zero units and report success. "
        "Pass None deliberately, or fix the caller that produced an empty slice.")
    ids = ", ".join(str(int(m)) for m in movements)
    return f"{sql} AND {column} IN ({ids})"


def piece_tonics(conn: sqlite3.Connection, *,
                 movements: tuple[int, ...] | None = None) -> dict[int, int]:
    """{piece or movement id: tonic_pc} for every two-voice unit with a stated key.
    Shared by the ruler (load_region) and the miner (gesture_mine). `movements` narrows
    the read to a slice; None reads the whole corpus."""
    if is_canonical_schema(conn):
        return _canonical_tonics(conn, movements=movements)
    rows = conn.execute(
        restrict("SELECT ID, InferPitch FROM vPiece WHERE Tracks = ?",
                 column="ID", movements=movements), (_TWO_VOICE,)).fetchall()
    return {pid: _PITCH_CLASS[str(p)] for pid, p in rows if str(p) in _PITCH_CLASS}


def _canonical_tonics(conn: sqlite3.Connection, *,
                      movements: tuple[int, ...] | None = None) -> dict[int, int]:
    """Catalogue key where there is one, else the Tier-2 detected opening key area.

    The Tier-2 fallback is only consulted when it exists: a corpus that has not been
    interpreted (phase 9) simply yields fewer movements, which is a smaller region and not a
    wrong one. Reaching for a detected key where the catalogue HAS one would be the reverse of
    the 2026-07-22 ruling.
    """
    out: dict[int, int] = {}
    catalogue = restrict(_CANONICAL_TONICS, column="m.ID", movements=movements)
    for movement, work_key in conn.execute(catalogue, (_TWO_VOICE,)):
        parsed = parse_key(work_key)
        if parsed is not None:
            out[int(movement)] = parsed[0]
    for movement, key in _detected(conn, movements=movements):
        if movement not in out and str(key).split()[0] in _PITCH_CLASS:
            out[int(movement)] = _PITCH_CLASS[str(key).split()[0]]
    return out


def _detected(conn: sqlite3.Connection, *,
              movements: tuple[int, ...] | None = None) -> list[tuple[int, str]]:
    """The Tier-2 opening key area per movement, or nothing if Tier 2 has not been built."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND "
                        "name = 'tKeyArea'").fetchone():
        return []
    sql = restrict(_DETECTED_TONICS, column="movement", movements=movements)
    return [(int(m), str(k)) for m, k in conn.execute(sql)]


def piece_notes(conn: sqlite3.Connection, *,
                movements: tuple[int, ...] | None = None) -> dict[int, list[Row]]:
    """Every two-voice unit's notes as {id: [Row, ...]}, in ONE bulk query.
    Shared by the ruler and the miner. `movements` narrows the read to a slice, and it
    narrows it in SQL rather than after the fetch: the whole-corpus read is 3.5M rows,
    which is the wrong thing to pull across for a four-movement slice."""
    canonical = is_canonical_schema(conn)
    sql = _CANONICAL_NOTES_SQL if canonical else _LEGACY_NOTES_SQL
    column = "m.ID" if canonical else "t.piece"
    out: dict[int, list[Row]] = {}
    for pid, off, midi, dur, line, bar, beat in conn.execute(
            restrict(sql, column=column, movements=movements), (_TWO_VOICE,)):
        out.setdefault(pid, []).append(
            Row(offset=off, midi=midi, duration=dur, track=str(line),
                bar=bar, beat=beat, pitch=""))
    return out


def load_region(db_path: str, rng: random.Random | None = None, *,
                movements: tuple[int, ...] | None = None) -> list[list[float]]:
    """The composer's region: the 29-d gesture vector of every clean two-voice
    unit in ``db_path`` (``rng`` given => contour-scrambled, the order control).

    `movements` restricts the region to a SLICE. It is a filter and it is separate from
    any naming label on purpose (#0228): the engine used to pass the slice's NAME to the
    miner and nothing at all to the region, so a four-movement slice reported the whole
    corpus's 247 pieces under the slice's own name."""
    conn = open_ro(db_path)
    tonics = piece_tonics(conn, movements=movements)
    notes = piece_notes(conn, movements=movements)
    conn.close()
    region: list[list[float]] = []
    for pid, tonic in tonics.items():
        vector = feature_vector(notes.get(pid, []), tonic, rng)
        if vector is not None:
            region.append(vector)
    return region
