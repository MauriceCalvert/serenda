"""The movement's HOME key, taken as a given -- never inferred.

Operator ruling 2026-07-22: a named piece takes its home key from the CATALOGUE. That is
what keeps the degree layer Tier 1: the catalogue is an external fact, whereas a detected
key is a judgement and belongs to Tier 2.

`tWork.work_key` is that catalogue field, written in engraved form with Unicode
accidentals (`E-flat major`). The alternative, `vMovement.key_sig`, is the MIDI file's
key signature and is NOT usable: measured 2026-07-30, it reads `C` for works in G major,
B-flat major and G minor alike, because a file with no key signature set defaults to C.
That is the same unreliability the retired `InferPitch` had.

Coverage, measured on the built corpus: 1019 of 1226 movements (83.1%) carry a clean
major/minor catalogue key; 200 carry none; 7 are ambiguous (`E major / C major`). The
degree layer is WITHHELD for the remaining 207 rather than guessed -- a wrong tonic
mislabels every degree in the movement, which is worse than an honest absence.

Accidentals follow CLAUDE.md: ASCII in code, the glyph produced from its code point.
"""
from __future__ import annotations

import re
import sqlite3

_SHARP = "\u266f"     # MUSIC SHARP SIGN, as engraved in the catalogue (L019: escape,
_FLAT = "\u266d"      #   never the literal glyph -- code stays ASCII)
# '<tonic><accidental?> <mode>'. Anything else -- a modal key ('G Mixolydian'), an
# ambiguous one ('E major / C major'), or NULL -- is refused rather than coerced.
_KEY = re.compile(f"^([A-G][{_SHARP}{_FLAT}]?) (major|minor)$")
# Engraved tonic -> pitch class. Both spellings of each black key appear in the
# catalogue, so both are listed; the INTERNAL sharp default does not apply to parsing
# a name someone else wrote.
_PC: dict[str, int] = {
    "C": 0, f"C{_SHARP}": 1, f"D{_FLAT}": 1, "D": 2, f"D{_SHARP}": 3, f"E{_FLAT}": 3,
    "E": 4, "F": 5, f"F{_SHARP}": 6, f"G{_FLAT}": 6, "G": 7, f"G{_SHARP}": 8,
    f"A{_FLAT}": 8, "A": 9, f"A{_SHARP}": 10, f"B{_FLAT}": 10, "B": 11,
}


def parse_key(work_key: str | None) -> tuple[int, str] | None:
    """(tonic pitch class, 'major'|'minor') from a catalogue key, or None if it is not
    one clean major/minor key. Pure, so the refusal is testable without a corpus."""
    if not work_key:
        return None
    match = _KEY.match(work_key.strip())
    if match is None:
        return None
    tonic = match.group(1)
    assert tonic in _PC, (
        f"catalogue key {work_key!r} parsed to tonic {tonic!r}, which is not a note name. "
        f"The regex and the pitch-class table have diverged.")
    return _PC[tonic], match.group(2)


def home_key(conn: sqlite3.Connection, movement: int) -> tuple[int, str] | None:
    """The movement's catalogue home key, or None when the catalogue does not state one
    unambiguously. The caller withholds the degree layer rather than substituting C major.
    """
    row = conn.execute(
        "SELECT w.work_key FROM vMovement m JOIN tWork w ON w.ID = m.work "
        "WHERE m.ID = :movement", {"movement": movement}).fetchone()
    assert row is not None, (
        f"movement {movement}: no vMovement row, so no work to take a key from.")
    return parse_key(row[0])
