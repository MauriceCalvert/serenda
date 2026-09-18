"""Reading `tNote` off the corpus: the chain `tNote -> tActuator -> tMovement -> tFile`, joined.

Every arrow is a foreign key and the half-open tick-window read is GONE (CLAUDE.md). Junk notes
(`tNoteJunk`) are left out here, so every later count reads the same notes.
"""
from __future__ import annotations

import collections
import sqlite3
from dataclasses import dataclass
from typing import Sequence

from nvoice_bar_role import MIN_GATE
from nvoice_voice_bar import Note, Stream
from nvoice_settings import ONSET_DECIMALS, QUARTERS_PER_WHOLE, STREAMS


_META_SQL = ("SELECT m.time_num, m.time_den, f.ppq, m.genre FROM tMovement m JOIN tFile f ON f.ID = m.file "
             "WHERE m.ID = ?")
_ACTUATOR_SQL = "SELECT ID, ordinal FROM tActuator WHERE movement = ? ORDER BY ordinal"
_NOTE_SQL = ("SELECT n.Offset, n.onset_tick, n.release_tick, n.midiNote, n.bar FROM tNote n WHERE n.actuator = ? "
             "AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID) ORDER BY n.onset_tick, n.midiNote")
STREAM_OVERLAP_SLACK = STREAMS.gate("overlap_slack")


@dataclass(frozen=True)
class TickNote:
    offset: float
    onset_tick: int
    release_tick: int
    pitch: int
    bar: int | None





def _meta(conn: sqlite3.Connection, movement_id: int) -> tuple[int | None, int | None, int, str]:
    row = conn.execute(_META_SQL, (movement_id,)).fetchone()
    assert row is not None, f"movement {movement_id}: no tMovement/tFile row"
    return row[0], row[1], int(row[2]), str(row[3] or "")

def read_actuators(conn: sqlite3.Connection, movement_id: int) -> list[tuple[int, list[TickNote]]]:
    """(actuator ordinal, non-junk notes by onset tick then pitch) per actuator, in ordinal order."""
    out = []
    for actuator_id, ordinal in conn.execute(_ACTUATOR_SQL, (movement_id,)).fetchall():
        rows = conn.execute(_NOTE_SQL, (actuator_id,)).fetchall()
        assert all(r[0] is not None for r in rows), (
            f"movement {movement_id} actuator {ordinal}: tNote.Offset is NULL; the quantise pass did not run")
        out.append((int(ordinal), [TickNote(float(r[0]), int(r[1]), int(r[2]), int(r[3]),
                                            None if r[4] is None else int(r[4])) for r in rows]))
    return out

def stream_of(source: int, rows: Sequence[TickNote], ppq: int) -> Stream:
    """Revision 2's stream: notes grouped by onset, each ending at min(onset + gate, next onset)."""
    assert rows, f"stream_of: actuator {source} has no notes"
    whole = QUARTERS_PER_WHOLE * ppq
    by_onset: dict[float, list[tuple[int, float]]] = collections.defaultdict(list)
    for r in rows:
        by_onset[round(r.offset, ONSET_DECIMALS)].append((r.pitch, (r.release_tick - r.onset_tick) / whole))
    onsets = sorted(by_onset)
    notes: list[Note] = []
    overlaps = 0
    for i, onset in enumerate(onsets):
        gate = max(g for _, g in by_onset[onset])
        following = onsets[i + 1] if i + 1 < len(onsets) else None
        overlaps += following is not None and gate - (following - onset) > STREAM_OVERLAP_SLACK
        end = onset + max(gate, MIN_GATE)
        end = min(end, following) if following is not None else end
        notes.extend(Note(onset, end, p) for p, _ in by_onset[onset])
    chord = sum(len(v) for v in by_onset.values() if len(v) > 1) / len(rows)
    return Stream(source=source, notes=tuple(sorted(notes, key=lambda n: (n.off, -n.pitch))), onsets=tuple(onsets),
                  chord_share=chord, overlap_share=overlaps / max(1, len(onsets) - 1))
