"""Read exact, movement-relative MIDI positions via the canonical foreign keys."""
import sqlite3
from fractions import Fraction
from pathlib import Path

from analysis.grammar_audit.audit_types import Attack, HarmonicWindow, MetreChange, Movement, Note, Score

_ROSTER = """
SELECT v.ID, v.catalog, v.catalog_number, v.ordinal, v.sourceFile, f.sha256,
       m.origin_tick, v.ppq, v.time_num, v.time_den
FROM vMovement v
JOIN tMovement m ON m.ID = v.ID JOIN tFile f ON f.ID = m.file
WHERE v.catalog = ? AND v.composer = ?
ORDER BY v.ID
"""
_NOTES = """
SELECT a.ordinal, n.onset_tick, n.midiNote, n.release_tick, d.note IS NOT NULL, n.bar
FROM tActuator a JOIN tNote n ON n.actuator = a.ID
LEFT JOIN tNoteReleaseDoubt d ON d.note = n.ID
WHERE a.movement = ?
ORDER BY n.onset_tick, a.ordinal, n.midiNote, n.ID
"""
_METRE = """
SELECT at_tick, num, den FROM tMovementMetre WHERE movement = ? ORDER BY at_tick
"""
_BACH = ("BWV", "J. S. Bach")
_ATTRIBUTED = ("BWV Anh", "attributed to J. S. Bach")
_QUARTERS_PER_WHOLE = 4


def open_corpus(path: Path) -> sqlite3.Connection:
    assert path.is_file(), f"canonical corpus does not exist: {path}"
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def roster(conn: sqlite3.Connection, *, attributed: bool) -> tuple[Movement, ...]:
    names = (_BACH, _ATTRIBUTED) if attributed else (_BACH,)
    return tuple(Movement(*row) for population in names for row in conn.execute(_ROSTER, population))


def _time(tick: int, movement: Movement) -> Fraction:
    return Fraction(tick - movement.origin, movement.ppq * _QUARTERS_PER_WHOLE)


def read_score(conn: sqlite3.Connection, movement: Movement, *, with_harmony: bool = False) -> Score:
    notes = tuple(Note(Attack(part, _time(onset, movement), pitch),
                       _time(end, movement), bool(doubt), bar)
                  for part, onset, pitch, end, doubt, bar in conn.execute(_NOTES, (movement.id,)))
    changes = tuple(MetreChange(_time(tick, movement), num, den)
                    for tick, num, den in conn.execute(_METRE, (movement.id,)))
    harmony = _harmony(conn, movement) if with_harmony else ()
    return Score(movement, notes, changes, harmony)


def _harmony(conn: sqlite3.Connection, movement: Movement) -> tuple[HarmonicWindow, ...]:
    query = "SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset, ID"
    return tuple(HarmonicWindow(Fraction(str(start)), Fraction(str(start)) + Fraction(str(span)), root, quality)
                 for start, span, root, quality in conn.execute(query, (movement.id,)))
