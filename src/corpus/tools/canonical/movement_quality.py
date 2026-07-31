"""The per-movement quality vector -- computed, handed to selection, and NOT stored.

E14: keep the verdict and drop the workings. The old `tEncoding` stored a decision's
INPUTS in perpetuity -- eight metrics computed once, used once, and read by nothing
outside the build and its own three tests. A decision's audit trail belongs in a build
report, not in the schema, and a stored metric can go stale against the notes it
describes while a computed one cannot.

What survives the pass is `tMovement.preferred` + `preference_reason`: the verdict, and
why. What it costs is that re-running selection means re-measuring rather than
re-sorting a table -- and the re-measure reads the notes the corpus already holds, so it
is a query, not a re-read of the MIDI.

Two metrics from the old vector are gone rather than moved. `tempo_events` is dead
outright (E13 drops tempo). `gate_constant` was never ranked -- it stores a REGIME, not
a magnitude, whose numeric order is the REVERSE of its quality order (ruling D6) -- so
it was a per-source diagnostic that selection could not use.

`nonbinary_durations` stays a diagnostic and is never ranked: a movement legitimately
written in even values scores 0, so ranking on it would prefer the wrong reading of
simple movements.
"""
from __future__ import annotations

import sqlite3
import statistics
from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import JUNK_MAX
from corpus.tools.canonical.quantise_grid import (COARSE, FINE, OFF,
                                                  distance_to_fine_grid, onset_grid_fit)

_BINARY_LADDER = tuple(2.0 ** -k for k in range(-1, 11))
_BINARY_EPS = 1e-9

_NOTES = """
SELECT n.onset_tick, n.Duration, n.durationDoubt, n.bar, j.reason AS junk_reason
FROM tNote n JOIN tActuator a ON a.ID = n.actuator
LEFT JOIN tNoteJunk j ON j.note = n.ID
WHERE a.movement = ?"""


@dataclass(frozen=True)
class MovementQuality:
    notes: int
    junk_notes: int
    is_junk: int
    onsets_displaced: int
    duration_doubt: int
    grid_class: str
    onset_dispersion: float
    metre_reliable: int
    nonbinary_durations: int
    actuators: int


def measure_quality(conn: sqlite3.Connection) -> dict[int, MovementQuality]:
    """The vector for every movement, keyed by tMovement.ID."""
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    out: dict[int, MovementQuality] = {}
    for movement_id, ppq, actuators in conn.execute(
            "SELECT m.ID, f.ppq, (SELECT COUNT(*) FROM tActuator a "
            "WHERE a.movement = m.ID) FROM tMovement m JOIN tFile f ON f.ID = m.file "
            "ORDER BY m.ID").fetchall():
        rows = cur.execute(_NOTES, (int(movement_id),)).fetchall()
        out[int(movement_id)] = _measure(rows=rows, ppq=int(ppq),
                                         actuators=int(actuators),
                                         movement_id=int(movement_id))
    return out


def _measure(*, rows: list, ppq: int, actuators: int,
             movement_id: int) -> MovementQuality:
    assert rows, (
        f"movement {movement_id} covers no notes -- the load pass skips an empty window "
        f"(E10), so a movement with none was written by something that does not.")
    junk = sum(1 for r in rows if r["junk_reason"] is not None)
    fits = [onset_grid_fit(onset_tick=int(r["onset_tick"]), ppq=ppq) for r in rows]
    dispersion = statistics.pstdev(
        [float(distance_to_fine_grid(onset_tick=int(r["onset_tick"]), ppq=ppq))
         for r in rows]) if len(rows) > 1 else 0.0
    return MovementQuality(
        notes=len(rows), junk_notes=junk, is_junk=int(junk / len(rows) > JUNK_MAX),
        onsets_displaced=fits.count(OFF),
        duration_doubt=sum(1 for r in rows if r["durationDoubt"] == 1),
        grid_class=_grid_class(fits), onset_dispersion=dispersion,
        metre_reliable=int(all(r["bar"] is not None for r in rows)),
        nonbinary_durations=_nonbinary(rows), actuators=actuators)


def _grid_class(fits: list[str]) -> str:
    if OFF in fits:
        return "flagged"
    return FINE if FINE in fits else COARSE


def _nonbinary(rows: list) -> int:
    """Durations outside the binary ladder -- a diagnostic, never a rank key."""
    return sum(1 for r in rows
               if r["Duration"] is not None and not _is_binary(float(r["Duration"])))


def _is_binary(value: float) -> bool:
    """Is the duration a plain power of two in whole notes (1/1024 ... 2)?

    Comparing against the ladder directly has no floor. Scaling by 64 and testing for
    an integer power of two would call every value SHORTER than 1/64 non-binary, which
    is wrong for the capped-fallback durations the rest branch can emit.
    """
    return any(abs(value - b) < _BINARY_EPS for b in _BINARY_LADDER)
