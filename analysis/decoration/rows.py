"""Note-row loading for the decorator (the read edge, A008).

``NoteRow`` is the pristine per-note datum the pure decorators operate on. Notes are
ordered by ``(rawOffset, -midiNote)`` -- the same onset ordering the corpus reader and
the ``.note`` serialisation use (never let it diverge).

CONTRACT (#0193): that order is an IDENTITY order, matching the `.note` row sequence --
it is NOT the axis of the values emitted, which are the quantised ``offset``/``duration``.
The two axes can disagree. Any consumer doing something POSITIONAL (indexing a
neighbour, taking a window, breaking on an onset) must first re-sort by
``(offset, midi)``, as ``line.py``, ``figures._by_voice``, ``slices.frames``,
``nct_context.ordered_voices`` and ``nct_suspension._voice_index`` all do. Reading a
neighbour straight off this list is the defect #0193 fixed in ``cadence_build``.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class NoteRow:
    note_id: int
    voice: str | None
    midi: int
    offset: float       # quantised Offset, whole notes
    duration: float     # quantised Duration, whole notes
    bar: int
    beat: float


def load_piece_notes(conn: sqlite3.Connection, piece: int) -> list[NoteRow]:
    """All notes of a piece as ordered ``NoteRow``s."""
    rows = conn.execute(
        "SELECT n.ID, n.voice, n.midiNote, n.Offset, n.Duration, n.bar, n.beat "
        "FROM tNote n JOIN tTrack t ON n.track = t.ID WHERE t.piece = ? "
        "ORDER BY n.rawOffset, -n.midiNote", (piece,)).fetchall()
    return [NoteRow(nid, v, m, float(o), float(d), int(b), float(be))
            for nid, v, m, o, d, b, be in rows]


def piece_ids(conn: sqlite3.Connection) -> list[int]:
    return [p for (p,) in conn.execute("SELECT ID FROM tPiece ORDER BY ID")]
