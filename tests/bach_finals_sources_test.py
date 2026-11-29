"""The Bach finals are mined from running closes: a recitative is refused (`extract_bach_finals.FINAL_SOURCES_SQL`).

dcml_programme.md S6: a secco recitative's close is a declamatory cadence over a held continuo; drawn as a running
final (BWV 207/5, newly metred by S3) it left toccata G/1003 four stray treble notes for an ending. The catalogue
titles name them, written out or abbreviated (`Recit.`, `Recit Aeolus`). MUST-REJECT both spellings; MUST-ACCEPT
an aria, a chorus and an untitled movement, so a rule refusing more than recitatives fails here.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))

from extract_bach_finals import FINAL_SOURCES_SQL  # noqa: E402

_TITLES: dict[int, str] = {
    1: "5.Recitative (Soprano, Bass) Dem nur allein",
    2: "Recit Aeolus",
    3: "Recit. Der Her ist gut",
    4: "3.Aria (Tenor) Zieht euren Fuss",
    5: "1.Chorus Herr, unser Herrscher",
    6: "",
}


def _sources() -> set[int]:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tCadence (movement INTEGER, is_final INTEGER)")
    conn.execute("CREATE TABLE vMovement (ID INTEGER, catalog_number TEXT, key TEXT, actuators INTEGER, "
                 "movement_title TEXT)")
    for mid, title in _TITLES.items():
        conn.execute("INSERT INTO tCadence VALUES (?, 1)", (mid,))
        conn.execute("INSERT INTO vMovement VALUES (?, '207', 'D major', 4, ?)", (mid, title))
    return {int(r[0]) for r in conn.execute(FINAL_SOURCES_SQL)}


def check_a_recitative_is_not_a_final_source() -> None:
    assert not _sources() & {1, 2, 3}


def check_every_other_movement_still_is() -> None:
    assert _sources() == {4, 5, 6}
