"""Canonical-schema loader, yielding the harness's own `Piece`/`Row` types.

`corpus_reader` speaks the LEGACY schema (`tPiece`/`vPiece`); `canonical.db` has no
`vPiece` view (the name is deliberately poisoned so a stale legacy reader fails loudly
rather than misjoining ids -- CLAUDE.md "Musical Analysis"). This module is the
narrow bridge: it reads the canonical schema and returns the SAME frozen dataclasses,
so every downstream digest works on both corpora unchanged. It is NOT the full
consumer repoint of canonical_corpus_spec.md S13 -- it repoints one reader, not the
harness.

Canonical read conventions this honours:
  * the MOVEMENT is the unit, and `vMovement` resolves which reading of it to serve --
    `tMovement.preferred` (E14) over the query `(work, ordinal)` (E18);
  * note membership is the FOREIGN KEY `tNote.actuator -> tActuator.movement` (E3).
    The half-open tick window is gone: it was a range predicate standing in for a key,
    and every consumer reimplemented it;
  * `onset_tick` is GIVEN and authoritative -- order by it, never by the derived
    `rawOffset`/`Offset`, and (since #0225) take the VALUES from it too. The stored
    offset/bar/beat are anchored on the movement's first NOTE rather than on
    `tMovement.origin_tick`, so a movement opening on a rest or an upbeat carries a whole
    grid rotated by the distance between the two. `analysis.io.canonical_grid` derives the
    grid from the given ticks through the corpus's OWN metre helpers, and this reader no
    longer reads the stamped columns at all. It does not repair them -- repairing a value
    downstream is illegal (D008); see that module's docstring;
  * the read unit is the ACTUATOR, which is given, not inferred (there is no voice
    surface: no `tVoice`, no `tNote.voice`). `(track, channel)` is elided into it at
    load and dropped (E5/E6), so `Row.track` carries the actuator id as its label;
  * a note that should not sound has a `tNoteJunk` row and is EXCLUDED here;
  * `Duration` is derived from the inter-onset interval, so where an actuator is
    polyphonic a held note carries a truncated one. That count is surfaced in the
    header as `durationdoubt` rather than silently dropped: a digest that cares about
    length must read the ratio and say so;
  * a movement the corpus could not BAR is REFUSED here, not coerced. 116 canonical
    movements carry NULL bar/beat throughout because their metre map was unusable, and
    that absence is a fact the corpus states rather than a hole to fill -- see
    `analysis.io.barring`, which also gives a driver the predicate to partition a slice
    on instead of meeting the refusal one movement at a time.

NO TEMPO. The legacy `.note` header carries one and the canonical corpus does not: tempo
is dropped entire (E13), being 111,497 events changing inside 82% of movements -- rubato
painted in by a sequencer. The key is therefore ABSENT from the header this returns rather
than served empty, so a digest that needs a tempo fails on a missing key instead of
quietly reading 0 as a fact. `features.py` already treats it as optional.
"""
from __future__ import annotations

import sqlite3

from analysis.io.barring import assert_barrable
from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.corpus_reader import Piece, Row, pitch_name

# Movement header columns from vMovement -> lowercase keys. Those that overlap the legacy
# `.note` header (notes/timenum/timeden/tracks) keep their legacy names so a consumer's
# metre helper works on either corpus unchanged. `tempo` is not among them any more.
_HEADER_SQL = """
    SELECT sourceFile, catalog, catalog_number, work_title, movement_title, ordinal,
           notes, actuators, time_num, time_den, duration_doubt
    FROM vMovement WHERE ID = :movement
"""
# Ordered by the GIVEN onset_tick, and now SELECTING it: offset/bar/beat are derived from
# it here rather than read from the rotated stamped columns (#0225, module docstring). The
# -midiNote and release_tick components mirror corpus_reader's stable within-onset
# ordering. `Duration` is kept as stored -- it is an inter-onset interval, a DIFFERENCE of
# two onsets, so the anchor cancels and the rotation cannot reach it.
_NOTE_SQL = """
    SELECT n.onset_tick, n.Duration, n.actuator, n.midiNote
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :movement AND j.note IS NULL
    ORDER BY n.onset_tick, -n.midiNote, n.release_tick
"""


def load_movement(conn: sqlite3.Connection, movement_id: int,
                  *, limit: int | None = None) -> Piece:
    """A canonical movement's header + note rows as the harness's `Piece`.

    `Row.track` is the ACTUATOR identity -- the given read unit -- not a voice. It stays
    a STRING because `Row` is shared with the legacy reader, where the label really is
    text; inside the corpus the actuator is an integer foreign key, and the two layers
    are correctly different. `Row.offset`/`Row.duration` are whole notes, as on the
    legacy path, and both are now MOVEMENT-relative (E2) -- measured from the movement's
    NOTATED start, not from its first sounding note (#0225). `limit` caps to an opening
    window of that many notes, applied AFTER ordering.
    """
    assert limit is None or limit > 0, (
        f"load_movement: limit must be a positive note count or None, got {limit!r}")
    # BEFORE the grid is built. 116 canonical movements are deliberately unbarred, and that
    # is a state the reader MEETS rather than a corruption it can assume away; `barring`
    # gives the fuller of the two diagnoses, naming what `metre_authority` says about why.
    assert_barrable(conn, movement_id)
    grid: MovementGrid = movement_grid(conn, movement_id)
    rows = [_row(grid=grid, onset_tick=int(tick), duration=float(dur),
                 actuator=int(actuator), midi=int(midi))
            for tick, dur, actuator, midi
            in conn.execute(_NOTE_SQL, {"movement": movement_id})]
    assert rows, (
        f"movement {movement_id}: no notes. Either the id is not a movement, it is not "
        f"the PREFERRED reading of its (work, ordinal) set, or every note under its "
        f"actuators carries a tNoteJunk row. Check "
        f"`SELECT * FROM vMovement WHERE ID = {movement_id}`."
    )
    return Piece(piece_id=movement_id, header=_read_header(conn, movement_id),
                 rows=rows if limit is None else rows[:limit])


def _row(*, grid: MovementGrid, onset_tick: int, duration: float,
         actuator: int, midi: int) -> Row:
    """One note as the harness's `Row`, with its position derived from the given tick."""
    bar, beat = grid.bar_beat(onset_tick=onset_tick)
    return Row(offset=float(grid.offset(onset_tick=onset_tick)), midi=midi,
               duration=duration, track=str(actuator), bar=bar, beat=float(beat),
               pitch=pitch_name(midi))


def _read_header(conn: sqlite3.Connection, movement_id: int) -> dict[str, str]:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    row = cur.execute(_HEADER_SQL, {"movement": movement_id}).fetchone()
    assert row is not None, (
        f"movement {movement_id}: no vMovement row. There is deliberately NO vPiece "
        f"view in canonical.db -- if you meant a legacy corpus, use corpus_reader."
    )
    work = f'{row["catalog"]} {row["catalog_number"]}'.strip()
    return {
        "sourcefile": str(row["sourceFile"] or ""),
        "notes": str(row["notes"] or ""),
        # The `.note` convention calls this `Tracks`; under the entity model the count of
        # sounding streams IS the actuator count, so the legacy KEY is kept (a consumer's
        # metre helper works on either corpus) while the VALUE comes from the entity that
        # replaced it. No `tempo` key at all -- see the module docstring.
        "tracks": str(row["actuators"] or ""),
        "timenum": str(row["time_num"] or ""),
        "timeden": str(row["time_den"] or ""),
        "work": work,
        "worktitle": str(row["work_title"] or ""),
        "movementtitle": str(row["movement_title"] or ""),
        "ordinal": str(row["ordinal"] or ""),
        "durationdoubt": str(row["duration_doubt"] or 0),
    }
