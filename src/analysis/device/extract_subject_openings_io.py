"""The voice-faithful heads mine's corpus reader (IO around `extract_subject_openings`; subject_quality_first.md
P2).

`read_openings` reads every preferred movement over the canonical chain tNote -> tActuator -> tMovement ->
tFile -> tWork (joins, never tick windows): junk notes excluded, only bar-bearing notes, in onset order. It
keeps J.S. Bach's own catalogue (BWV) and SKIPS, counted by reason and never defaulted: another catalogue
(BWV Anh, Wq, H, F), a movement with no bar-bearing note, a movement with no key, and every opening
`extract_subject_openings.opening_of` refuses. It never calls `extract_countersubject_streams.metre_of`,
which asserts one metre per movement: an opening is read in the movement's own opening metre. The head's
START is read through the corpus's own bar authority, the movement's metre map
(analysis.io.canonical_grid.movement_grid): a movement whose notes carry bars has a usable one.

THE KEY is tMovement.key where it parses to one key, else the catalogue tWork.work_key. Reading the DB
directly recovers the work-keyed movements the corpus/samples read withholds (its NULL-key defect), among
them 33 of the 48 WTC fugues.
"""
from __future__ import annotations

import sqlite3
from collections import Counter

from analysis.device.countersubject_types import CsMovementRow, CsNoteRow
from analysis.device.extract_countersubject_streams import _ALTERNATIVES
from analysis.device.extract_subject_openings import SubjectOpening, opening_of
from analysis.io.canonical_grid import movement_grid
from corpus.tools.canonical.decorate_key import parse_key

# J.S. Bach's own catalogue (R2: Bach only). BWV Anh, Wq, H and F works are skipped and counted.
_CATALOG: str = "BWV"

_MOVEMENTS_SQL: str = """
SELECT m.ID, w.catalog, w.catalog_number, m.title, m.time_num, m.time_den, m.origin_tick, f.ppq, m.key,
       w.work_key, (SELECT COUNT(*) FROM tMovementMetre mm WHERE mm.movement = m.ID)
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
WHERE m.preferred = 1
ORDER BY w.catalog, CAST(w.catalog_number AS INTEGER), w.catalog_number, m.ordinal, m.ID"""

_NOTES_SQL: str = """
SELECT a.ordinal, n.midiNote, n.onset_tick, n.release_tick, n.Duration, n.durationDoubt
FROM tNote n JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID
WHERE a.movement = ? AND j.note IS NULL AND n.bar IS NOT NULL
ORDER BY n.onset_tick, a.ordinal, n.midiNote"""

POPULATION: str = (
    "every preferred movement read; kept: catalog BWV (BWV Anh, Wq, H and F skipped), keyed by tMovement.key "
    "where it parses to one key else tWork.work_key, bar-bearing non-junk notes; refused openings skipped "
    "and counted by reason, never defaulted")

_SKIP_NO_NOTES: str = "no bar-bearing notes"
_SKIP_NO_KEY: str = "no key (neither tMovement.key nor tWork.work_key names one key)"


def _one_key(label: str | None) -> bool:
    """Whether *label* names one '<tonic> major|minor' key; alternatives must spell the same key."""
    if not label:
        return False
    keys: set[tuple[int, str] | None] = {parse_key(half) for half in label.split(_ALTERNATIVES)}
    return len(keys) == 1 and None not in keys


def _notes(conn: sqlite3.Connection, movement: int) -> list[CsNoteRow]:
    """The movement's bar-bearing non-junk notes, in onset order."""
    return [CsNoteRow(ordinal=int(o), midi=int(m), onset_tick=int(t),
                      release_tick=None if r is None else int(r),
                      duration=None if d is None else float(d), duration_doubt=int(q))
            for o, m, t, r, d, q in conn.execute(_NOTES_SQL, (movement,))]


def _opening(conn: sqlite3.Connection, movement: tuple) -> SubjectOpening | str:
    """One movement's opening, or the reason it is skipped."""
    mid, catalog, number, title, num, den, origin, ppq, key, work_key, changes = movement
    if catalog != _CATALOG:
        return f"catalog {catalog} (not J.S. Bach's BWV)"
    notes: list[CsNoteRow] = _notes(conn, int(mid))
    if not notes:
        return _SKIP_NO_NOTES
    label: str | None = next((lab for lab in (key, work_key) if _one_key(lab)), None)
    if label is None:
        return _SKIP_NO_KEY
    assert num is not None and den is not None, (
        f"BWV {number} {title!r}: its notes carry bars but the movement states no metre -- fix the corpus")
    row = CsMovementRow(label=f"BWV {number} {title}", time_num=int(num), time_den=int(den),
                        origin_tick=int(origin), ppq=int(ppq), key_label=label, metre_changes=int(changes))
    return opening_of(row, notes, bwv=str(number), title=title or "", metre=movement_grid(conn, int(mid)).metre)


def read_openings(conn: sqlite3.Connection) -> tuple[list[SubjectOpening], Counter[str]]:
    """Every kept movement's opening, in catalogue order, and every skip counted by its reason. The
    movements read are the openings plus the skips."""
    openings: list[SubjectOpening] = []
    skipped: Counter[str] = Counter()
    for movement in conn.execute(_MOVEMENTS_SQL).fetchall():
        read: SubjectOpening | str = _opening(conn, movement)
        if isinstance(read, str):
            skipped[read] += 1
            continue
        openings.append(read)
    return openings, skipped
