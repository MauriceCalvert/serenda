"""The derived tNote columns, stamped: rawOffset, Offset, Duration, bar, beat,
durationDoubt.

MOVEMENT-scoped now, where it used to be source-scoped. That is not a rename: under the
entity model the movement is the unit a metre belongs to (E13) and the unit a consumer
reads, so three things become right that were approximations before.

  * **Bars are numbered from the MOVEMENT's start.** They used to be file-absolute,
    which meant the third movement of a combined file opened at bar 214. The movement's
    origin is `tMovement.origin_tick`, its NOTATED start -- the bar line at or before its
    window, decided once at load by `plan_metre.notated_origin` (#0225). It is emphatically
    NOT the first onset: on an upbeat or a leading rest those differ, and taking the first
    note rotates every bar and beat below it.
  * **`Offset` is movement-relative** for the same reason, so a consumer reading one
    movement gets whole-note positions from its own beginning.
  * **"the final note" means the movement's final note**, so the F2 end-of-piece rule
    fires once per movement rather than once per file.

The GATE MODEL stays a FILE fingerprint: it describes how the sequencer that wrote this
file treated note-off, which is a property of the writing tool and not of the music, so
it is measured across every movement in the file and applied to each.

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
from corpus.tools.canonical.quantise_streams import (build_streams, file_shortfalls,
                                                     movement_note_rows)

logger = logging.getLogger("canonical_quantise")

QUANTISE_PASS = "quantise"
QUANTISE_VERSION = "2.0.0"          # 2.x: movement-scoped (E2/E13)

_UPDATE = ("UPDATE tNote SET rawOffset = ?, Offset = ?, Duration = ?, bar = ?, "
           "beat = ?, durationDoubt = ?, quantise_stamp = ? WHERE ID = ?")


def quantise_all(conn: sqlite3.Connection, *, ran_at: str) -> int:
    """Quantise every movement of every file; returns the derivation id."""
    derivation = mint_derivation(conn, pass_name=QUANTISE_PASS,
                                 version=QUANTISE_VERSION, ran_at=ran_at)
    unusable = 0
    for file_id, ppq in conn.execute("SELECT ID, ppq FROM tFile ORDER BY ID").fetchall():
        model = gate_model(shortfalls=file_shortfalls(conn, file_id=int(file_id)),
                           ppq=int(ppq))
        for movement_id, in conn.execute(
                "SELECT ID FROM tMovement WHERE file = ? ORDER BY ordinal",
                (int(file_id),)).fetchall():
            # Read ONCE and passed to both, per #0225's own plan: the bar lines and the
            # note offsets must be measured from the same zero or the metre map slides
            # against the notes it numbers.
            origin = movement_origin(conn, movement_id=int(movement_id))
            metre = movement_metre(conn, movement_id=int(movement_id), ppq=int(ppq))
            unusable += int(not metre.usable)
            rows = _quantise_movement(conn, movement_id=int(movement_id), ppq=int(ppq),
                                      metre=metre, model=model, derivation=derivation,
                                      origin=origin)
            conn.executemany(_UPDATE, rows)
    logger.info("quantise: %d movements wrote NULL bar/beat (metre unusable)", unusable)
    return derivation


def movement_metre(conn: sqlite3.Connection, *, movement_id: int, ppq: int) -> MetreMap:
    """The movement's metre stream, relative to its own start.

    The metre in force at the start is on tMovement; every later change is a
    tMovementMetre row. Numerator-1 signatures never reach either -- an anacrusis is not
    a metre (finding 0220) -- so nothing here has to filter them out again.
    """
    head = conn.execute("SELECT time_num, time_den FROM tMovement WHERE ID = ?",
                        (movement_id,)).fetchone()
    if head is None or head[0] is None:
        return build_metre_map(changes=())
    origin = movement_origin(conn, movement_id=movement_id)
    changes = [(0.0, int(head[0]), int(head[1]))]
    changes += [(whole_notes(tick=int(at_tick) - origin, ppq=ppq), int(num), int(den))
                for at_tick, num, den in conn.execute(
                    "SELECT at_tick, num, den FROM tMovementMetre WHERE movement = ? "
                    "ORDER BY at_tick", (movement_id,))]
    return build_metre_map(changes=tuple(changes))


def movement_origin(conn: sqlite3.Connection, *, movement_id: int) -> int:
    """The movement's NOTATED start -- its bar 1, and the zero of its offsets.

    Read from `tMovement.origin_tick`, decided at LOAD by `plan_metre.notated_origin`. It used
    to be `MIN(onset_tick)`, the movement's first NOTE, which is the notated downbeat only
    where the movement opens on the beat with no rest; on an upbeat, a leading rest or a window
    boundary inside a combined file it rotated every bar and beat in the movement, silently,
    and stored a note notated on beat 2 as beat 1 (#0225).

    It cannot be recomputed here, which is why it is a column: the window boundary is discarded
    after planning and the numerator-1 anacrusis markers are filtered out of the metre stream,
    so by this point nothing survives that could tell a pickup from a downbeat.

    PUBLIC because it is the only place the anchor is read. It was private, and #0225's fix
    reached only its own callers while `_quantise_movement` kept a second, divergent anchor
    of its own -- so every reader that needs the origin takes it from here (A007), rather
    than each re-querying the column and being free to disagree about what it means.
    """
    row = conn.execute(
        "SELECT origin_tick FROM tMovement WHERE ID = ?", (movement_id,)).fetchone()
    assert row is not None, (
        f"movement {movement_id} has no tMovement row, so it has no notated origin. Either "
        f"the id is not a movement, or this DB predates the origin_tick column (#0225) and "
        f"needs a rebuild: tools/corpus/build_canonical.cmd.")
    return int(row[0])


def _quantise_movement(conn: sqlite3.Connection, *, movement_id: int, ppq: int,
                       metre: MetreMap, model: GateModel, derivation: int,
                       origin: int) -> list[tuple]:
    """Stamp one movement's derived columns, measured from its NOTATED origin.

    `origin` is a PARAMETER, not a local: it used to be `min(onset_tick)` computed here,
    which is what survived #0225's fix and rotated 443 of 1242 metred movements. The
    caller reads it once so the metre map and these offsets share one zero.
    """
    rows = movement_note_rows(conn, movement_id=movement_id)
    if not rows:
        return []
    assert origin <= min(int(r["onset_tick"]) for r in rows), (
        f"movement {movement_id}: notated origin {origin} lies AFTER its first onset "
        f"{min(int(r['onset_tick']) for r in rows)}, so a note would sound before the bar "
        f"it is numbered in. plan_metre.notated_origin returns the greatest bar line at or "
        f"before the movement's window, so this means the stored column is wrong.")
    streams = build_streams(rows)
    final_onset = max(int(r["onset_tick"]) for r in rows)
    end_of_sound = max(int(r["release_tick"]) for r in rows)
    return [_note_row(chord=chord, note=note, nxt=nxt, ppq=ppq, model=model,
                      metre=metre, derivation=derivation, final_onset=final_onset,
                      end_of_sound=end_of_sound, origin=origin)
            for chords in streams.values()
            for chord, nxt in zip(chords, list(chords[1:]) + [None])
            for note in chord.notes]


def _note_row(*, chord, note, nxt, ppq: int, model: GateModel, metre: MetreMap,
              derivation: int, final_onset: int, end_of_sound: int,
              origin: int) -> tuple:
    gate = note.release_tick - note.onset_tick
    if nxt is not None:
        rec = recover_interior(ioi=nxt.onset_tick - chord.onset_tick, gate=gate,
                               model=model, ppq=ppq)
    else:
        rec = recover_final(gate=gate, model=model, ppq=ppq,
                            is_source_final=chord.onset_tick == final_onset,
                            cap_ticks=end_of_sound - note.onset_tick)
    offset = whole_notes(tick=note.onset_tick - origin, ppq=ppq)
    bar, beat = bar_and_beat(offset=offset, metre=metre) if metre.usable \
        else (None, None)
    return (float(offset), float(offset), float(rec.duration), bar,
            float(beat) if beat is not None else None, rec.doubt, derivation,
            note.note_id)
