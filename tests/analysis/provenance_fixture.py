"""Synthetic corpus DBs for the provenance + membership gate checks.

The real corpora are gitignored (main-checkout only), so every check builds its schema
from scratch here and runs everywhere rather than skipping. Not named `*_test.py`, so
pytest imports it without collecting it (the `tests/corpus/canonical_fixture.py` pattern).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

# The passes canonical.db actually carries (read from the built corpus 2026-07-30). Kept
# here as the realistic default so individual checks can vary one field deliberately.
DERIVATIONS: tuple[tuple[str, str, str], ...] = (
    ("load", "1.0.0", "2026-07-29T15:09:24"),
    ("select", "1.0.0", "2026-07-29T15:09:24"),
)


def make_legacy(path: Path, ids: list[int]) -> str:
    """A minimal LEGACY corpus: a vPiece carrying just what the gate and total_bars read."""
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE vPiece (ID INTEGER PRIMARY KEY, TimeNum INT, TimeDen INT)")
    conn.executemany("INSERT INTO vPiece (ID, TimeNum, TimeDen) VALUES (?, 4, 4)",
                     [(i,) for i in ids])
    conn.commit()
    conn.close()
    return str(path)


def make_canonical(path: Path, ids: list[int],
                   derivations: tuple[tuple[str, str, str], ...] = DERIVATIONS,
                   *, notes: "dict[int, list[tuple[int | None, bool]]] | None" = None,
                   authority: str = "midi") -> str:
    """A minimal CANONICAL corpus: `tMovement` (what the schema probe looks for),
    `tDerivation` (what the stamp is built from) and `vMovement` (the membership surface).

    Deliberately NO `vPiece`: the real canonical.db poisons that name (S12), so a gate
    that still reads it fails here rather than in production.

    `notes` adds the note surface `analysis.io.barring` and `device_bars.total_bars` read:
    `{movement id: [(bar, is_junk), ...]}` over `tActuator`/`tNote`/`tNoteJunk`, membership
    being the foreign key `tNote.actuator -> tActuator.movement` (E3). A `None` bar is an
    UNBARRED note -- how the corpus states that a movement's metre map was unusable -- and
    `authority` is what `metre_authority` then reports as the cause.
    """
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, metre_authority TEXT)")
    conn.execute("CREATE TABLE tDerivation (ID INTEGER PRIMARY KEY, pass TEXT NOT NULL, "
                 "version TEXT NOT NULL, ran_at TEXT NOT NULL, UNIQUE (pass, version))")
    conn.execute("CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INT NOT NULL)")
    conn.execute("CREATE TABLE tNote (ID INTEGER PRIMARY KEY, actuator INT NOT NULL, bar INT)")
    conn.execute("CREATE TABLE tNoteJunk (note INTEGER PRIMARY KEY)")
    conn.executemany("INSERT INTO tDerivation (pass, version, ran_at) VALUES (?, ?, ?)",
                     list(derivations))
    conn.executemany("INSERT INTO tMovement (ID, metre_authority) VALUES (?, ?)",
                     [(i, authority) for i in ids])
    conn.execute("CREATE VIEW vMovement AS SELECT ID FROM tMovement")
    for movement, rows in (notes or {}).items():
        cur = conn.execute("INSERT INTO tActuator (movement) VALUES (?)", (movement,))
        for bar, junk in rows:
            note = conn.execute("INSERT INTO tNote (actuator, bar) VALUES (?, ?)",
                                (cur.lastrowid, bar)).lastrowid
            if junk:
                conn.execute("INSERT INTO tNoteJunk (note) VALUES (?)", (note,))
    conn.commit()
    conn.close()
    return str(path)
