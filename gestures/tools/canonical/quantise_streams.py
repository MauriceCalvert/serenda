"""Split a source's notes into (track, channel) streams of same-onset chords.

The line proxy until phase 3 (voice separation) lands: a stream is what one actuator
plays on one channel, and IOIs are measured along it. A chord -- several notes at one
onset -- shares one IOI, so the notes are grouped before the interval is taken;
otherwise a chord's members would each report an IOI of zero.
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


def build_streams(rows: list) -> dict[tuple[int, int], tuple[Chord, ...]]:
    """{(track, channel) -> chords in onset order}, from tNote rows of one source."""
    grouped: dict[tuple[int, int], dict[int, list[StreamNote]]] = {}
    for row in rows:
        key = (int(row["track"]), int(row["channel"]))
        onset = int(row["onset_tick"])
        grouped.setdefault(key, {}).setdefault(onset, []).append(StreamNote(
            note_id=int(row["ID"]), onset_tick=onset,
            release_tick=int(row["release_tick"])))
    streams: dict[tuple[int, int], tuple[Chord, ...]] = {}
    for key, by_onset in grouped.items():
        streams[key] = tuple(
            Chord(onset_tick=onset,
                  notes=tuple(sorted(notes, key=lambda n: n.note_id)))
            for onset, notes in sorted(by_onset.items()))
    return streams


def stream_shortfalls(chords: tuple[Chord, ...]) -> list[int]:
    """(IOI - gate) for each consecutive chord pair -- the delta estimator's input."""
    return [chords[i + 1].onset_tick - chords[i].onset_tick - chords[i].max_gate
            for i in range(len(chords) - 1)]


def source_note_rows(conn, *, source_id: int) -> list:
    """One source's notes, in id order, with the columns the streams need.

    The single reader for both phase 4 (which needs the streams to recover
    durations) and phase 5 (which needs them again for gate_constant): two copies of
    this query drifting apart would let the quality column describe a different
    stream partition than the durations were built from (A007).
    """
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    return cur.execute(
        "SELECT n.ID, n.track, n.channel, n.onset_tick, n.release_tick FROM tNote n "
        "JOIN tTrack t ON n.track = t.ID WHERE t.source = ? ORDER BY n.ID",
        (source_id,)).fetchall()


def source_shortfalls(conn, *, source_id: int) -> tuple[int, ...]:
    """Every consecutive-pair shortfall across the source's streams."""
    streams = build_streams(source_note_rows(conn, source_id=source_id))
    return tuple(s for chords in streams.values() for s in stream_shortfalls(chords))
