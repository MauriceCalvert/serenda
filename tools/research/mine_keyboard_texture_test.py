"""tools/research/mine_keyboard_texture: the grip reader on a hand-built in-memory database (design S6.3, S9 'Miner').

`_staff_onsets` reads every pitch of a staff per onset, gate > 0: a zero-gate duplicate (the corpus's 215 artefacts,
each twinning a sounding row of its pitch) is dropped, not read as a grip; the staff is the actuator of the higher
(lower) mean pitch, the one `_staff_bars` reads, so the figure and the grips see one staff; `_sounding` reads a
staff as sounding from a note's onset to its release."""
from __future__ import annotations

import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_keyboard_texture as mkt  # noqa: E402

_ROWS: tuple[tuple[int, int, int, int, int, int, float], ...] = (
    # (ID, actuator, midi, onset, release, bar, beat): actuator 1 the upper staff, 2 the lower
    (1, 1, 76, 0, 360, 1, 1.0), (2, 1, 72, 0, 360, 1, 1.0),
    (3, 1, 72, 0, 0, 1, 1.0),                                   # a zero-gate duplicate of 72
    (4, 1, 77, 360, 720, 1, 2.0),
    (5, 2, 48, 0, 720, 1, 1.0), (6, 2, 55, 720, 1080, 1, 3.0))


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("create table tActuator (ID integer, movement integer)")
    conn.execute("create table tNote (ID integer, actuator integer, midiNote integer, onset_tick integer, "
                 "release_tick integer, bar integer, beat real)")
    conn.execute("create table tNoteJunk (note integer)")
    conn.executemany("insert into tActuator values (?, ?)", [(1, 9), (2, 9)])
    conn.executemany("insert into tNote values (?, ?, ?, ?, ?, ?, ?)", _ROWS)
    return conn


def check_a_zero_gate_duplicate_is_dropped_and_every_sounding_pitch_kept() -> None:
    upper = mkt._staff_onsets(_db(), 9, 8, upper=True)
    assert upper == {0: (1, Fraction(0), {76: 360, 72: 360}), 360: (1, Fraction(1, 8), {77: 720})}


def check_the_lower_staff_is_the_lower_mean_pitch_and_sounds_from_onset_to_release() -> None:
    lower = mkt._staff_onsets(_db(), 9, 8, upper=False)
    assert lower == {0: (1, Fraction(0), {48: 720}), 720: (1, Fraction(1, 4), {55: 1080})}
    sounds = mkt._sounding(lower)
    assert [sounds(t) for t in (0, 360, 719, 720, 1079, 1080)] == [True, True, True, True, True, False]
