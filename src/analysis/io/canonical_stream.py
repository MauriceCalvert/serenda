"""A movement as per-ACTUATOR note streams, with its written-out ornaments already signed.

The ONE place the corpus becomes engine-shaped notes (A007). Finding #0235's warning is
that per-consumer exemptions would be three fixes for one cause, so the collapse is applied
HERE, once, and every consumer takes streams from this module rather than running its own
query and its own reduction: the checker leg (`analysis.proof.corpus_check`) and the
`.note` writer that carries collapsed openings to the miner both read it.

Per ACTUATOR because that is the corpus's given read unit -- one producer of sound, a hand
(E5/E6). Pooling a movement's notes and collapsing the pool would interleave two lines and
read their alternation as a trill neither hand plays. Nothing here separates voices: that
is refused work, measured and excised (`canonical_corpus_spec.md` S4a).
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from analysis.io.canonical_grid import MovementGrid
from analysis.io.ornament_collapse import SignedNote, collapse_stream

# Junk notes are excluded, never silently kept: a `tNoteJunk` row says the corpus knows
# that note should not sound. Ordering is by the GIVEN onset_tick, never the stamped
# rawOffset, which is rotated on 443 of 1242 metred movements (#0233/#0225).
_NOTE_SQL = """
    SELECT n.onset_tick, n.Duration, n.actuator, n.midiNote
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :movement AND j.note IS NULL
    ORDER BY n.onset_tick, -n.midiNote
"""


def exact_duration(duration: float, *, ppq: int) -> Fraction:
    """The stored REAL `Duration` back as the rational it encodes.

    `Duration` is an inter-onset interval -- a difference of two onset ticks over
    `4 * ppq` -- so it lies exactly on the tick grid and the denominator bound is that
    grid, not a tolerance. This RECOVERS a value, it does not round one: the round trip is
    asserted, so a duration that is not on the grid throws instead of being quietly
    approximated (D008 -- nothing downstream repairs).
    """
    grid: int = 4 * ppq
    exact: Fraction = Fraction(duration).limit_denominator(grid)
    assert abs(float(exact) - duration) < 1.0 / (grid * grid), (
        f"stored Duration {duration!r} is not on the {grid}-per-whole-note tick grid, so "
        f"it is not an inter-onset interval of this movement's ticks. Either ppq is wrong "
        f"or the duration was written by something other than canonical_quantise.")
    return exact


def raw_streams(conn: sqlite3.Connection, movement_id: int,
                *, grid: MovementGrid) -> dict[int, list[SignedNote]]:
    """`{actuator id -> its onset-ordered notes}`, in whole notes from the notated origin."""
    out: dict[int, list[SignedNote]] = {}
    for tick, duration, actuator, midi in conn.execute(
            _NOTE_SQL, {"movement": movement_id}):
        out.setdefault(int(actuator), []).append(SignedNote(
            onset=grid.offset(onset_tick=int(tick)),
            duration=exact_duration(float(duration), ppq=grid.ppq),
            pitch=int(midi)))
    assert out, (
        f"movement {movement_id}: no sounding note under any actuator. Either the id is "
        f"not a movement or every note carries a tNoteJunk row.")
    return out


def signed_streams(conn: sqlite3.Connection, movement_id: int, *, grid: MovementGrid,
                   metre: tuple[int, int],
                   ) -> tuple[dict[int, list[SignedNote]], tuple[str, ...]]:
    """The same streams with each actuator's ornaments collapsed, plus every refusal.

    Refusals are RETURNED rather than logged away: a sub-floor group this cannot name is a
    fact about the corpus, and a driver that reports it says how much of the movement the
    pass actually spoke for -- the shape `simultaneity_refusal` and `barring` already use.
    """
    signed: dict[int, list[SignedNote]] = {}
    refusals: list[str] = []
    for actuator, stream in sorted(raw_streams(conn, movement_id, grid=grid).items()):
        collapsed, refused = collapse_stream(notes=stream, metre=metre)
        signed[actuator] = collapsed
        refusals.extend(f"actuator {actuator}: {why}" for why in refused)
    return signed, tuple(refusals)
