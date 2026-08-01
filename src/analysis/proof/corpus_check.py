"""Run the engine's own hard-fault checker over a REAL corpus movement (rung R6).

The ceiling measurement of the Bach-vs-engine divergence study: before asking why the
engine does not decide as Bach did, establish that its constraint set PERMITS what Bach
did. A fault here is a claim about the checker, not about Bach -- the precedent is
`@d27debab`, where nine R015 flags over clean 2-voice Bach turned out to be two engine
bugs (compound-metre strong beats, the appoggiatura) and one narrow rule.

Scope, stated because a silent partial check reads as a pass:
  * `spans=None` -- R016 span boundaries are not checked, and D012 severity has no cadence
    windows, so every `unprepared_dissonance` lands as a WARNING. Errors are therefore the
    honest headline and dissonance warnings the interesting reading;
  * `harmonic_grid=None` -- the L010 chromatic warrant and cross-relation checks do not
    run. They cannot: the grid is a PLANNED artefact and Bach's did not survive him. Any
    claim about chromatic licence needs the grid inferred first, which is separate work;
  * `voice_ranges=None` -- `PIECE_DEFAULT_RANGE` is the harpsichord's own compass, which
    is the right instrument for this repertoire.

VOICE IS ASSIGNED BY REGISTER, not by `tActuator.ordinal`, which is MIDI order and
explicitly not register (CLAUDE.md "Musical Analysis"). Voice 0 is the higher-sounding
actuator. The voice-crossing check reads voice 0 sounding below voice 1, so feeding it
ordinals would report crossings wherever a file happened to store the left hand first.

AN ACTUATOR IS NOT A VOICE, and that is the measurement, not an inconvenience. The engine's
`Note.voice` is a monophonic line -- `_split_by_voice` asserts it outright -- while an
actuator is one PRODUCER OF SOUND, a hand, which may sound two notes at once. Where a
movement double-stops there is no faithful mapping, and the three ways out are all worse
than refusing:

  * splitting an actuator's simultaneities into sub-voices INVENTS a voice surface. That
    is refused work, not deferred work: it was built, run corpus-wide, measured, and it
    degraded gait, contour and imitation alike (`canonical_corpus_spec.md` S4a);
  * keeping the top note of each chord DESTROYS the music being measured -- the ceiling
    would then be a ceiling on a reduction, not on Bach;
  * asserting kills the run, so one double-stopped movement costs the other fourteen.

So the refusal is served as a QUERY (`simultaneity_refusal`), the shape `barring` and
`vNoteStrict` already use for the corpus's other honest absences. The COUNT of movements
the engine's note domain cannot express is itself a result of rung R6.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from analysis.io.canonical_grid import MovementGrid, movement_grid
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceFault
from common.domain import Note

_NOTE_SQL = """
    SELECT n.onset_tick, n.Duration, n.actuator, n.midiNote
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :movement AND j.note IS NULL
    ORDER BY n.onset_tick, -n.midiNote
"""


def _exact(duration: float, *, ppq: int) -> Fraction:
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


def _voice_of(conn: sqlite3.Connection, movement_id: int) -> dict[int, int]:
    """Actuator id -> voice index, ordered by REGISTER (0 = highest-sounding)."""
    rows = conn.execute(
        "SELECT a.ID, AVG(n.midiNote) FROM tActuator a JOIN tNote n ON n.actuator = a.ID "
        "WHERE a.movement = :movement GROUP BY a.ID", {"movement": movement_id}).fetchall()
    assert rows, f"movement {movement_id}: no actuator carries a note."
    return {int(act): i
            for i, (act, _) in enumerate(sorted(rows, key=lambda r: -float(r[1])))}


_SIMULTANEITY_SQL = """
    SELECT n.actuator, n.onset_tick, COUNT(*) AS voices
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :movement AND j.note IS NULL
    GROUP BY n.actuator, n.onset_tick HAVING COUNT(*) > 1
"""


def simultaneity_refusal(conn: sqlite3.Connection, movement_id: int) -> str:
    """Why this movement cannot enter the engine's note domain, or `''` if it can.

    A driver PARTITIONS a slice on this and says so, exactly as `barring` requires: quietly
    checking only the expressible movements would report a ceiling measured on a subset
    while reading as a ceiling on the family.
    """
    rows = conn.execute(_SIMULTANEITY_SQL, {"movement": movement_id}).fetchall()
    if not rows:
        return ""
    widest = max(int(r[2]) for r in rows)
    return (f"movement {movement_id}: {len(rows)} moments where one actuator sounds up to "
            f"{widest} notes at once. The engine's `Note.voice` is a monophonic line "
            f"(`_split_by_voice` asserts it); an actuator is a hand and may double-stop. "
            f"Neither splitting it into sub-voices (an invented voice surface -- refused "
            f"work) nor keeping the top note (a reduction, not the music) would measure "
            f"what R6 asks, so the movement is refused whole.")


def movement_notes(conn: sqlite3.Connection,
                   movement_id: int) -> tuple[list[Note], tuple[int, int]]:
    """A real movement as the engine's own `Note` list, plus its metre.

    `degree` is 1 throughout and `local_key` is None: neither is a corpus fact, and the
    checks that read them (the chromatic warrant) are the ones this deliberately does not
    run. Stating that here is cheaper than a reader inferring a degree from the placeholder.
    """
    grid: MovementGrid = movement_grid(conn, movement_id)
    voice = _voice_of(conn, movement_id)
    assert len(grid.metre.segments) == 1, (
        f"movement {movement_id} changes metre {len(grid.metre.segments)} times, and "
        f"`check_piece` takes ONE metre for the whole piece -- its strong-beat and "
        f"crossing checks would read every bar after the first change against the wrong "
        f"grid. Check a single-metre movement, or give the checker a metre map.")
    segment = grid.metre.segments[0]
    notes = [Note(pitch=int(midi), onset=grid.offset(onset_tick=int(tick)),
                  duration=_exact(float(dur), ppq=grid.ppq),
                  voice=voice[int(actuator)], degree=1)
             for tick, dur, actuator, midi
             in conn.execute(_NOTE_SQL, {"movement": movement_id})]
    assert notes, f"movement {movement_id}: no notes to check."
    return notes, (segment.num, segment.den)


def check_movement(conn: sqlite3.Connection, movement_id: int) -> list[PieceFault]:
    """Every hard fault the engine's checker finds in a real movement."""
    notes, metre = movement_notes(conn, movement_id)
    return check_piece(notes=notes, metre=metre)
