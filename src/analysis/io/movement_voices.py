"""One movement as its VOICES on the exact grid, plus the metre they are measured in.

Four of this campaign's measuring tools (subject length, entry spacing, the beat-vertical
census, the episode read) need the same three reads: which metre the movement is in, which
actuator sounds which notes, and where each actuator sits in MIDI order. Each is one query
and a conversion, and four copies of them would be four chances to disagree about what a
voice is (A007).

A VOICE HERE IS AN ACTUATOR -- one producer of sound, the corpus's given read unit. There is
no `tVoice` and no `tNote.voice`: separation was built, measured and refused. So a
two-actuator movement gives two voices and a three-actuator one three, and an actuator that
sounds a double stop is one voice sounding two notes, not two voices.

METRE CHANGES ARE REFUSED, not averaged. Every measurement downstream is in bars of the
movement's own metre, and a movement that changes metre has no single such bar; it is
refused by name so the caller counts it out of its population rather than reporting a
number in two units at once.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from analysis.form.beat_grid import as_fraction
from analysis.io.canonical_reader import load_movement

# The closed set of reasons a movement states no single bar length.
METRE_REFUSALS: tuple[str, ...] = ("no_metre", "metre_change")

_METRE_SQL = "SELECT time_num, time_den FROM tMovement WHERE ID = ?"
_CHANGE_SQL = "SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?"
_ORDINAL_SQL = "SELECT ID, ordinal FROM tActuator WHERE movement = ? ORDER BY ordinal"


def metre_or_refusal(conn: sqlite3.Connection, movement: int) -> "tuple[int, int] | str":
    """The movement's one metre, or a `METRE_REFUSALS` token naming why it has none.

    A refusal token, not an exception: a slice is a population, and a movement the corpus
    cannot give one bar length is COUNTED OUT of it by name in the artefact, not allowed to
    end the run. The tool reports the token; nothing here defaults or averages."""
    row = conn.execute(_METRE_SQL, (movement,)).fetchone()
    assert row is not None, f"movement {movement}: no tMovement row"
    if row[0] is None or row[1] is None:
        return "no_metre"
    if int(conn.execute(_CHANGE_SQL, (movement,)).fetchone()[0]) > 0:
        return "metre_change"
    return (int(row[0]), int(row[1]))


def movement_metre(conn: sqlite3.Connection, movement: int) -> tuple[int, int]:
    """The movement's one metre, for a caller that has already excluded the refusals."""
    metre = metre_or_refusal(conn, movement)
    assert not isinstance(metre, str), (
        f"movement {movement}: {metre} -- it has no single bar length, so a measurement in "
        f"bars has no unit. Read metre_or_refusal and count it out of the population by name")
    return metre


def actuator_ordinals(conn: sqlite3.Connection, movement: int) -> dict[str, int]:
    """`{actuator label -> tActuator.ordinal}`. The ordinal is MIDI order, NOT register."""
    return {str(actuator): int(ordinal)
            for actuator, ordinal in conn.execute(_ORDINAL_SQL, (movement,))}


def voice_rows(conn: sqlite3.Connection, movement: int
               ) -> dict[str, list[tuple[Fraction, Fraction, int]]]:
    """`{actuator label -> [(offset, duration, midi), ...]}`, offsets exact and in order."""
    out: dict[str, list[tuple[Fraction, Fraction, int]]] = {}
    for row in load_movement(conn, movement).rows:
        out.setdefault(row.track, []).append(
            (as_fraction(row.offset), as_fraction(row.duration), row.midi))
    for label in out:
        out[label].sort(key=lambda item: (item[0], item[2]))
    return out


def mean_midi(rows: list[tuple[Fraction, Fraction, int]]) -> float:
    """A voice's mean midi -- how the upper of two actuators is told from the lower, the
    `deco_context` convention. The actuator's ordinal is MIDI order and says nothing."""
    assert rows, "a voice with no notes has no mean pitch"
    return sum(midi for _o, _d, midi in rows) / len(rows)
