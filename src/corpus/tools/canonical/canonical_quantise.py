"""Phase 4 (spec S8): the derived tNote columns, stamped.

Source-scoped: every value is a pure function of that source's given rows, so windows
never change it (phase 5 aggregates per window afterwards). Writes rawOffset, Offset,
Duration, bar, beat, durationDoubt and quantise_stamp for every note of every source.

Named canonical_quantise (not quantise) because src/vendor/barok/utility/quantise.py
already exists -- M006 requires project-unique filenames.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.quantise_duration import recover_final, recover_interior
from corpus.tools.canonical.quantise_gate import GateModel, gate_model
from corpus.tools.canonical.quantise_grid import whole_notes
from corpus.tools.canonical.quantise_rebar import MetreMap, bar_and_beat, build_metre_map
from corpus.tools.canonical.quantise_streams import (build_streams, source_note_rows,
                                              stream_shortfalls)

logger = logging.getLogger("canonical_quantise")

QUANTISE_PASS = "quantise"
QUANTISE_VERSION = "1.0.0"

_UPDATE = ("UPDATE tNote SET rawOffset = ?, Offset = ?, Duration = ?, bar = ?, "
           "beat = ?, durationDoubt = ?, quantise_stamp = ? WHERE ID = ?")


def quantise_all(conn: sqlite3.Connection, *, ran_at: str) -> int:
    """Quantise every source; returns the derivation id."""
    derivation = mint_derivation(conn, pass_name=QUANTISE_PASS,
                                 version=QUANTISE_VERSION, ran_at=ran_at)
    unusable = 0
    for source_id, ppq in conn.execute(
            "SELECT ID, ppq FROM tSource ORDER BY ID").fetchall():
        metre = source_metre(conn, source_id=int(source_id), ppq=int(ppq))
        unusable += int(not metre.usable)
        rows = _quantise_source(conn, source_id=int(source_id), ppq=int(ppq),
                                metre=metre, derivation=derivation)
        conn.executemany(_UPDATE, rows)
    logger.info("phase 4: quantised; %d sources wrote NULL bar/beat (metre unusable)",
                unusable)
    return derivation


def source_metre(conn: sqlite3.Connection, *, source_id: int, ppq: int) -> MetreMap:
    """The source's effective metre stream: same-tick conflicts resolve LAST-wins."""
    rows = conn.execute(
        "SELECT s.at_tick, s.num, s.den FROM tTimeSignature s "
        "JOIN tTrack t ON s.track = t.ID WHERE t.source = ? "
        "ORDER BY s.at_tick, s.track, s.seq", (source_id,)).fetchall()
    effective: dict[int, tuple[int, int]] = {}
    for at_tick, num, den in rows:
        effective[int(at_tick)] = (int(num), int(den))
    changes = tuple((whole_notes(tick=tick, ppq=ppq), num, den)
                    for tick, (num, den) in sorted(effective.items()))
    return build_metre_map(changes=changes)


def _quantise_source(conn: sqlite3.Connection, *, source_id: int, ppq: int,
                     metre: MetreMap, derivation: int) -> list[tuple]:
    rows = source_note_rows(conn, source_id=source_id)
    if not rows:
        return []
    streams = build_streams(rows)
    shortfalls = tuple(s for chords in streams.values()
                       for s in stream_shortfalls(chords))
    model = gate_model(shortfalls=shortfalls, ppq=ppq)
    final_onset = max(int(r["onset_tick"]) for r in rows)
    end_of_sound = max(int(r["release_tick"]) for r in rows)
    return [_note_row(chord=chord, note=note, nxt=nxt, ppq=ppq, model=model,
                      metre=metre, derivation=derivation, final_onset=final_onset,
                      end_of_sound=end_of_sound)
            for chords in streams.values()
            for chord, nxt in zip(chords, list(chords[1:]) + [None])
            for note in chord.notes]


def _note_row(*, chord, note, nxt, ppq: int, model: GateModel, metre: MetreMap,
              derivation: int, final_onset: int, end_of_sound: int) -> tuple:
    gate = note.release_tick - note.onset_tick
    if nxt is not None:
        rec = recover_interior(ioi=nxt.onset_tick - chord.onset_tick, gate=gate,
                               model=model, ppq=ppq)
    else:
        rec = recover_final(gate=gate, model=model, ppq=ppq,
                            is_source_final=chord.onset_tick == final_onset,
                            cap_ticks=end_of_sound - note.onset_tick)
    offset = whole_notes(tick=note.onset_tick, ppq=ppq)
    bar, beat = bar_and_beat(offset=offset, metre=metre) if metre.usable \
        else (None, None)
    return (float(offset), float(offset), float(rec.duration), bar,
            float(beat) if beat is not None else None, rec.doubt, derivation,
            note.note_id)
