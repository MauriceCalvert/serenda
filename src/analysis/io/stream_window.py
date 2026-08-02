"""How many STREAMS a movement's opening window holds -- served as a query (#0256).

The exact shape of `analysis.io.barring`, and deliberately so: a reader handed one
movement must REFUSE it with a diagnosis, while a driver handed a slice must PARTITION it
and say what it dropped. `barring` is that pattern for the metre; this is it for the
treble/bass split.

The feature table names a TREBLE and a BASS stream, so a window holding one stream has
neither. The old code returned an empty bass there, and `bass_step_profile([])` then
emitted `step/leap/static = 0.0/0.0/0.0` with `max_pedal_run([]) == 1` -- four invented
numbers presented as measurements, on 42 movements corpus-wide. `features._treble_bass`
now refuses instead (L021), and this module is how a driver meets that refusal once, for
the whole slice, rather than one movement at a time.

**It is the OPENING WINDOW that decides, not the movement**, and the distinction is
load-bearing: `_OPENING = 128` notes is applied BEFORE the split, so the population of
streams a feature row sees is the population in the opening. BWV 543 exposes ONE actuator
in its first 128 notes and SIX across the movement -- two of them pedal, floor MIDI 26 --
so a movement-level count would call it measurable and the feature leg would still refuse
it. The query below counts distinct actuators inside the same window the reader takes.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

_NAMED = 12   # enough ids to recognise the set, few enough to read in a report

# Distinct actuators among the first `limit` notes in the reader's own order. The ORDER
# must match `canonical_reader._NOTE_SQL` exactly -- a different tie-break would count a
# different window -- so it is repeated here rather than approximated.
_WINDOW_STREAMS = """
    SELECT COUNT(DISTINCT actuator) FROM (
        SELECT n.actuator FROM tNote n
        JOIN tActuator a ON a.ID = n.actuator
        LEFT JOIN tNoteJunk j ON j.note = n.ID
        WHERE a.movement = :movement AND j.note IS NULL
        ORDER BY n.onset_tick, -n.midiNote, n.release_tick
        LIMIT :limit)
"""
_HAS_ACTUATOR = "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'tActuator'"

TREBLE_AND_BASS = 2      # the split names two streams, so it needs two


@dataclass(frozen=True)
class Splitting:
    """A slice split by whether each movement's opening window holds two streams."""
    splittable: tuple[int, ...]
    single_stream: tuple[int, ...]


def window_streams(conn: sqlite3.Connection, movement_id: int, *, limit: int) -> int:
    """Distinct actuators among the movement's first `limit` notes.

    A LEGACY corpus has no `tActuator`, and its streams are `tTrack` rows the feature
    reader resolves differently; rather than model a second schema here, it reports
    `TREBLE_AND_BASS` so a legacy slice partitions to "all splittable" and the reader's own
    refusal remains the gate. That is the honest division of labour: this module exists to
    spare a DRIVER the one-at-a-time refusal, not to replace it.
    """
    assert limit > 0, f"window_streams: limit must be a positive note count, got {limit}"
    if conn.execute(_HAS_ACTUATOR).fetchone() is None:
        return TREBLE_AND_BASS
    row = conn.execute(_WINDOW_STREAMS,
                       {"movement": movement_id, "limit": limit}).fetchone()
    return 0 if row is None else int(row[0])


def partition_splittable(conn: sqlite3.Connection, movement_ids: tuple[int, ...], *,
                         limit: int) -> Splitting:
    """Split a slice into the movements whose opening window has a treble AND a bass, and
    those whose window holds a single stream."""
    counts = {m: window_streams(conn, m, limit=limit) for m in movement_ids}
    return Splitting(
        splittable=tuple(m for m in movement_ids if counts[m] >= TREBLE_AND_BASS),
        single_stream=tuple(m for m in movement_ids if counts[m] < TREBLE_AND_BASS))


def splitting_note(splitting: Splitting, *, slice_name: str, limit: int) -> str:
    """The sentence a run record must carry when a slice lost movements, else `''`."""
    if not splitting.single_stream:
        return ""
    total = len(splitting.splittable) + len(splitting.single_stream)
    shown = ", ".join(str(m) for m in splitting.single_stream[:_NAMED])
    more = "" if len(splitting.single_stream) <= _NAMED else (
        f", ... and {len(splitting.single_stream) - _NAMED} more")
    return (f"slice {slice_name!r} measures features on {len(splitting.splittable)} of "
            f"{total} movements: {len(splitting.single_stream)} expose ONE stream in their "
            f"first {limit} notes, so they have no treble/bass pair and the feature leg "
            f"refuses them rather than emitting a 0.0/0.0/0.0 bass profile ({shown}{more})")
