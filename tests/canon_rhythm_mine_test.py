"""The canon RHYTHM mine (spec S0.3): the per-voice measurement, the pooling, the corpus reader's
register assertion, and the `insufficient_n` refusal. Falsifiers first (E007).

No corpus here: the pure mine is fed hand-built voices with known intervals and gaps, and the DB
reader is exercised against an in-memory SQLite carrying just the columns it queries.
"""

import sqlite3
from fractions import Fraction

import pytest

from analysis.device.extract_canon_rhythm import voice_rhythm
from theory.metre import metre_class
from analysis.device.extract_canon_rhythm_emit import emit
from analysis.device.extract_canon_rhythm_io import canonic_voices, mine_slice_canon_rhythm
from analysis.device.extract_canon_rhythm_table import tables_by_class

_Q = Fraction(1, 4)
_E = Fraction(1, 8)
_H = Fraction(1, 2)
_BAR = Fraction(1)


def _voice(*, movement=1, ordinal=1, role="canonic", onsets, soundings, metre=(4, 4), bar=_BAR):
    return voice_rhythm(movement=movement, ordinal=ordinal, role=role, metre=metre, bar=bar,
                        onsets=tuple(onsets), soundings=tuple(soundings))


# ---- metre_class ----------------------------------------------------------------------------

def check_metre_class_names_the_three_rhythm_classes() -> None:
    assert metre_class(metre=(4, 4)) == "simple"
    assert metre_class(metre=(3, 2)) == "simple"
    assert metre_class(metre=(3, 8)) == "triple_simple"
    assert metre_class(metre=(12, 8)) == "compound"
    assert metre_class(metre=(9, 16)) == "compound"


def check_metre_class_refuses_a_metre_it_cannot_classify() -> None:
    with pytest.raises(AssertionError, match="falls in no rhythm class"):
        metre_class(metre=(5, 8))


# ---- voice_rhythm ---------------------------------------------------------------------------

def check_a_voice_reproduces_its_own_intervals_gaps_and_windows() -> None:
    """Four crotchets over one bar, the second stopping a quaver early: one rest of an eighth."""
    v = _voice(onsets=[Fraction(0), _Q, _H, Fraction(3, 4)],
               soundings=[_Q, _E, _Q, _Q])
    assert v.iois == (_Q, _Q, _Q)
    assert v.rests == (_E,)
    assert v.longest_ioi == _Q
    assert v.rest_share == pytest.approx(float(_E / (3 * _Q)))
    # one bar of music: the sliding 2-bar window from the first onset covers all of it
    assert v.windows == ((False, True, True),)      # no minim, a quarter, a rest


def check_a_voice_too_short_to_carry_an_interval_refuses() -> None:
    with pytest.raises(AssertionError, match="at least two attacks"):
        _voice(onsets=[Fraction(0)], soundings=[_Q])


def check_the_windows_slide_by_one_bar() -> None:
    """Three bars of crotchets give three windows, each two bars wide from its own start."""
    onsets = [i * _Q for i in range(12)]
    v = _voice(onsets=onsets, soundings=[_Q] * 12)
    assert len(v.windows) == 3
    assert all(w == (False, True, False) for w in v.windows)


# ---- pooling --------------------------------------------------------------------------------

def _three_movements(role: str = "canonic") -> list:
    return [_voice(movement=m, role=role, onsets=[Fraction(0), _Q, _H], soundings=[_Q, _E, _H])
            for m in (1, 2, 3)]


def check_the_pooled_table_normalises_its_shares() -> None:
    table = tables_by_class(_three_movements())["simple"]["canonic"]
    assert table.movements == 3
    assert sum(table.value_share.values()) == pytest.approx(1.0)
    assert sum(table.long_value_share.values()) == pytest.approx(1.0)
    assert sum(table.rest_length_share.values()) == pytest.approx(1.0)
    assert set(table.long_value_share) == {_Q}      # both intervals are crotchets


def check_a_class_below_the_movement_floor_is_written_insufficient_n() -> None:
    """Two movements is one composer's two pieces, not a grammar: the table refuses at the draw."""
    thin = _three_movements()[:2]
    doc = emit(tables_by_class(thin), stamp_json="{}", movements=2,
               population="SELECT 1", excluded={})
    assert "insufficient_n: true" in doc and "movements: 2" in doc


# ---- the corpus reader ----------------------------------------------------------------------

def _db(rows: list[tuple[int, int, float, int, int]]) -> sqlite3.Connection:
    """An in-memory `vNoteStrict` of `(movement, actuator_ordinal, Offset, onset_tick,
    release_tick)` rows, plus the `vMovement` / `tMovementMetre` columns the reader asks for."""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE vNoteStrict (movement INT, actuator_ordinal INT, midiNote INT, "
                 "Offset REAL, onset_tick INT, release_tick INT, junk_reason TEXT)")
    conn.execute("CREATE TABLE vMovement (ID INT, ppq INT, time_num INT, time_den INT)")
    conn.execute("CREATE TABLE tMovementMetre (movement INT)")
    conn.execute("INSERT INTO vMovement VALUES (1, 4, 4, 4)")
    for movement, ordinal, offset, on, off in rows:
        conn.execute("INSERT INTO vNoteStrict VALUES (?, ?, ?, ?, ?, ?, NULL)",
                     (movement, ordinal, 60 + ordinal * 12 - 24, offset, on, off))
    return conn


def check_the_reader_asserts_the_bass_is_lowest_by_register() -> None:
    """`tActuator.ordinal` is MIDI order, not register (CLAUDE.md): a file whose third actuator is
    not the lowest is refused by name, never silently mined as a bass."""
    conn = _db([(1, 1, 0.0, 0, 4), (1, 1, 0.25, 4, 8),
                (1, 2, 0.0, 0, 4), (1, 2, 0.25, 4, 8),
                (1, 3, 0.0, 0, 4), (1, 3, 0.25, 4, 8)])
    conn.execute("UPDATE vNoteStrict SET midiNote = 90 WHERE actuator_ordinal = 3")
    with pytest.raises(AssertionError, match="is not below both canonic voices"):
        canonic_voices(conn, 1)


def check_the_reader_collapses_simultaneous_notes_into_one_attack() -> None:
    """An actuator may play a double stop; the voice's RHYTHM is its attack instants, and the
    attack sounds until the last of them releases."""
    conn = _db([(1, 1, 0.0, 0, 4), (1, 1, 0.0, 0, 8), (1, 1, 0.5, 8, 16),
                (1, 2, 0.0, 0, 8), (1, 2, 0.5, 8, 16)])
    voices, excluded = mine_slice_canon_rhythm(conn, [1])
    assert not excluded
    first = next(v for v in voices if v.ordinal == 1)
    assert first.iois == (_H,)                       # two attacks, not three
    assert first.rests == ()                         # the held note covers the whole interval


def check_a_movement_whose_metre_is_absent_is_excluded_and_counted() -> None:
    conn = _db([(1, 1, 0.0, 0, 4), (1, 1, 0.25, 4, 8),
                (1, 2, 0.0, 0, 4), (1, 2, 0.25, 4, 8)])
    conn.execute("UPDATE vMovement SET time_num = NULL")
    voices, excluded = mine_slice_canon_rhythm(conn, [1])
    assert voices == [] and excluded == {1: "no metre"}
