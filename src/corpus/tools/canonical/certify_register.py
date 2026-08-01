"""Preferred readings that are an OCTAVE-DISPLACED transcription of a rejected sibling.

`canonical_select` ranks on grid provenance, repair, metre and title. Nothing in the rule
set looks at REGISTER, so two transcriptions of one piece an octave apart are
indistinguishable to it and the winner is settled by unrelated criteria. BWV 847's
preferred reading opens C6 against the C5 the operator identified by ear, seating the
right hand a 17-semitone gap above the left in a close-textured piece (#0243).

REPORTED, NOT FAILED, and that is the finding's own ruling. Of the 10 pairs this surfaces,
BWV 526/530/572/588 are organ works where an 8' versus 4' transcription or a pedal part at
sounding versus notated pitch differs by an octave LEGITIMATELY, and BWV 1048 is an
ensemble work. Only BWV 847 is proven wrong, and it was proven by ear. A gate here would
fail the build over four decisions nobody has made; a report puts the list in front of the
person who can make them.

Method note (E007). The first detector written for this returned 0 and was WRONG: it
required the two readings to hold the same note COUNT, which excludes BWV 847 itself
(1,090 against 1,094) -- the one case already proven by hand. Openings are therefore
compared note-for-note over a fixed prefix and nothing else, and the known positive is run
through as a fixture. A sweep that has never returned its own positive control proves
nothing.
"""
from __future__ import annotations

import sqlite3

OPENING_NOTES = 8          # the prefix compared; a constant offset across all 8 is the tell
_SEMITONES_PER_OCTAVE = 12

# The highest-mean actuator: the hand carrying the tune, which is where a displacement
# shows. Ordering by mean pitch rather than by `tActuator.ordinal`, which is MIDI order
# and is NOT register (E5/E6).
_TOP_ACTUATOR = """
SELECT n.midiNote FROM tNote n
WHERE n.actuator = (SELECT a.ID FROM tActuator a JOIN tNote t ON t.actuator = a.ID
                    WHERE a.movement = ? GROUP BY a.ID ORDER BY AVG(t.midiNote) DESC
                    LIMIT 1)
ORDER BY n.onset_tick, n.midiNote LIMIT ?"""

_SETS = """
SELECT w.catalog, w.catalog_number, m.ordinal, m.ID, m.preferred
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
ORDER BY w.catalog, w.catalog_number, m.ordinal, m.ID"""


def _opening(conn: sqlite3.Connection, *, movement: int) -> tuple[int, ...]:
    return tuple(int(r[0]) for r in
                 conn.execute(_TOP_ACTUATOR, (movement, OPENING_NOTES)))


def octave_offset(*, preferred: tuple[int, ...],
                  other: tuple[int, ...]) -> int | None:
    """The whole-octave interval the two openings differ by, or None if they do not.

    Requires the FULL prefix on both sides and one constant offset across all of it: a
    displacement is a transcription decision, so it holds for every note, and demanding
    that is what keeps an ordinary difference of reading out of the report.
    """
    if len(preferred) < OPENING_NOTES or len(other) < OPENING_NOTES:
        return None
    offsets = {p - q for p, q in zip(preferred, other)}
    if len(offsets) != 1:
        return None
    offset = offsets.pop()
    return offset if offset and offset % _SEMITONES_PER_OCTAVE == 0 else None


def _groups(conn: sqlite3.Connection) -> dict[tuple, list[tuple[int, int]]]:
    sets: dict[tuple, list[tuple[int, int]]] = {}
    for catalog, number, ordinal, movement, preferred in conn.execute(_SETS):
        sets.setdefault((catalog, number, ordinal), []).append(
            (int(movement), int(preferred)))
    return sets


def displaced_readings(conn: sqlite3.Connection) -> list[str]:
    """One line per preferred reading displaced a whole octave from a rejected sibling."""
    out: list[str] = []
    for (catalog, number, ordinal), members in _groups(conn).items():
        chosen = [m for m, p in members if p]
        others = [m for m, p in members if not p]
        if not chosen or not others:
            continue
        opening = _opening(conn, movement=chosen[0])
        for other in others:
            offset = octave_offset(preferred=opening,
                                   other=_opening(conn, movement=other))
            if offset is not None:
                out.append(
                    f"register: {catalog} {number} ordinal {ordinal} prefers movement "
                    f"{chosen[0]}, whose opening is {offset:+d} semitones from rejected "
                    f"movement {other} -- adjudicate by ear (#0243)")
    return out
