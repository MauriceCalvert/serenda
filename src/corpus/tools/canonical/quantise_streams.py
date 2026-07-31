"""Split a movement's notes into ACTUATOR streams of same-onset chords.

The stream is the corpus's read unit, not a stand-in for something better: it is what
one actuator plays, it is GIVEN, and IOIs are measured along it. A chord -- several
notes at one onset -- shares one IOI, so the notes are grouped before the interval is
taken; otherwise a chord's members would each report an IOI of zero.

This used to key on the `(track, channel)` PAIR, reassembled from two columns on every
read. The pair is now elided into `tActuator` at load (E5/E6), so the stream is a
foreign key and the grouping is a GROUP BY rather than a reconstruction. Nothing about
the partition changed -- the same notes fall in the same streams -- only where the
identity lives.

There is no phase 3: a separator was built and measured, and every axis it was meant to
serve read BETTER off whole streams than off its claimed lines (finding 0209). The
stream is the answer, not the approximation.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class StreamNote:
    note_id: int
    onset_tick: int
    release_tick: int


@dataclass(frozen=True)
class Chord:
    onset_tick: int
    notes: tuple[StreamNote, ...]

    @property
    def max_gate(self) -> int:
        """The chord's longest gate -- the one that best shows a following rest."""
        return max(n.release_tick - n.onset_tick for n in self.notes)


def build_streams(rows: list) -> dict[int, tuple[Chord, ...]]:
    """{actuator -> chords in onset order}, from tNote rows."""
    grouped: dict[int, dict[int, list[StreamNote]]] = {}
    for row in rows:
        onset = int(row["onset_tick"])
        grouped.setdefault(int(row["actuator"]), {}).setdefault(onset, []).append(
            StreamNote(note_id=int(row["ID"]), onset_tick=onset,
                       release_tick=int(row["release_tick"])))
    return {actuator: tuple(
                Chord(onset_tick=onset,
                      notes=tuple(sorted(notes, key=lambda n: n.note_id)))
                for onset, notes in sorted(by_onset.items()))
            for actuator, by_onset in grouped.items()}


def stream_shortfalls(chords: tuple[Chord, ...]) -> list[int]:
    """(IOI - gate) for each consecutive chord pair -- the delta estimator's input."""
    return [chords[i + 1].onset_tick - chords[i].onset_tick - chords[i].max_gate
            for i in range(len(chords) - 1)]


def _rows(conn, sql: str, key: int) -> list:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    return cur.execute(sql, (key,)).fetchall()


_FILE_NOTES = (
    "SELECT n.ID, n.actuator, a.movement, n.onset_tick, n.release_tick "
    "FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
    "JOIN tMovement m ON m.ID = a.movement WHERE m.file = ? ORDER BY n.ID")
_MOVEMENT_NOTES = (
    "SELECT n.ID, n.actuator, a.movement, n.onset_tick, n.release_tick "
    "FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
    "WHERE a.movement = ? ORDER BY n.ID")


def file_note_rows(conn, *, file_id: int) -> list:
    """Every note of one file, in id order.

    The gate model is a FILE fingerprint -- it describes how the sequencer that wrote
    this file treated note-off -- so it is measured across every movement in it, while
    durations are recovered movement by movement.
    """
    return _rows(conn, _FILE_NOTES, file_id)


def movement_note_rows(conn, *, movement_id: int) -> list:
    return _rows(conn, _MOVEMENT_NOTES, movement_id)


def file_shortfalls(conn, *, file_id: int) -> tuple[int, ...]:
    """Every consecutive-pair shortfall across the file's streams."""
    streams = build_streams(file_note_rows(conn, file_id=file_id))
    return tuple(s for chords in streams.values() for s in stream_shortfalls(chords))
