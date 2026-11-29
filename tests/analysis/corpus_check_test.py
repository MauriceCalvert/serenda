"""Rung R6: real corpus movements entering the engine's note domain and its checker.

The two things that can silently corrupt the ceiling measurement are voice assignment
(an actuator is MIDI order, not register) and the refusal of a movement the domain cannot
express (a hand that double-stops). Both ship with a fixture that fails without them.
"""
from fractions import Fraction

import pytest

# `check_movement` is reached through the MODULE, never imported by name: pytest.ini makes
# `check_` the test prefix, so importing it here would collect the production function as a
# test case and error on a missing `conn` fixture.
from analysis.io.canonical_stream import exact_duration as _exact
from analysis.proof import corpus_check
from analysis.proof.corpus_check import (
    metre_refusal, movement_metre_refusal, movement_notes, simultaneity_refusal,
)
from tests.analysis.analysis_slice_fixture import MovementSpec, build

_PPQ = 480


def check_voice_is_assigned_by_register_not_by_actuator_ordinal() -> None:
    """The fixture stores the LOW actuator at ordinal 1, so ordinal order and register
    order disagree -- which is the whole point (`tActuator.ordinal` is MIDI order)."""
    conn = build(MovementSpec(movement=7, actuators=2, notes=4))
    notes, _ = movement_notes(conn, 7)
    top = [n for n in notes if n.voice == 0]
    bottom = [n for n in notes if n.voice == 1]
    assert min(n.pitch for n in top) > max(n.pitch for n in bottom), (
        "voice 0 must be the higher-sounding actuator; assigning by ordinal would invert "
        "it here and every voice-crossing verdict with it")
    ordinals = {int(r[0]): int(r[1]) for r in conn.execute(
        "SELECT ID, ordinal FROM tActuator WHERE movement = 7")}
    assert ordinals, "fixture built no actuators"


def check_a_double_stopped_actuator_is_refused_by_name() -> None:
    """Reject fixture: the engine's `Note.voice` is monophonic and a hand is not."""
    conn = build(MovementSpec(movement=8, actuators=1, notes=4, double_stop_at=2))
    why = simultaneity_refusal(conn, 8)
    assert "sounds up to 2 notes at once" in why, why
    assert "monophonic" in why, why


def check_a_monophonic_movement_is_not_refused() -> None:
    conn = build(MovementSpec(movement=9, actuators=2, notes=4))
    assert simultaneity_refusal(conn, 9) == ""


def check_a_refused_movement_would_otherwise_crash_the_checker() -> None:
    """The refusal is load-bearing: without it the run dies mid-slice, which is how the
    defect was found. This pins WHY the query exists, not just that it answers."""
    conn = build(MovementSpec(movement=10, actuators=2, notes=4, double_stop_at=2))
    assert simultaneity_refusal(conn, 10) != ""
    with pytest.raises(AssertionError, match="overlapping notes"):
        corpus_check.check_movement(conn, 10)


def check_exact_recovers_a_tuplet_duration_from_its_float() -> None:
    """A written-out ornament stores 1/48 as 0.0208333...; the tick grid recovers it."""
    assert _exact(1.0 / 48.0, ppq=_PPQ) == Fraction(1, 48)
    assert _exact(0.0625, ppq=_PPQ) == Fraction(1, 16)


def check_exact_refuses_a_duration_off_the_tick_grid() -> None:
    """Reject fixture: this RECOVERS a rational, it does not round one (D008)."""
    with pytest.raises(AssertionError, match="not on the .* tick grid"):
        _exact(0.0625 + 1e-3, ppq=_PPQ)


def check_a_metre_change_is_refused_rather_than_read_off_the_first_segment() -> None:
    """`check_piece` takes ONE metre; silently using the first segment would read every
    bar after a change against the wrong grid."""
    conn = build(MovementSpec(movement=11, actuators=1, notes=4))
    conn.execute("INSERT INTO tMovementMetre (movement, at_tick, num, den) "
                 "VALUES (11, ?, 3, 4)", (_PPQ * 4,))
    with pytest.raises(AssertionError, match="changes metre"):
        movement_notes(conn, 11)


def check_a_thirty_second_denominator_is_refused_by_name() -> None:
    """Reject fixture: a 12/32 bar (16 became a taken denominator with 12/16, 07f114954), and `check_piece` asserts a denominator in
    {2, 4, 8, 16}, so an R6 run met it as an assert and lost every movement after it. The refusal
    names the metre; the assert it replaces is pinned too, which is WHY the query exists."""
    conn = build(MovementSpec(movement=12, actuators=2, notes=4, time_num=12, time_den=32))
    why: str = movement_metre_refusal(conn, 12)
    assert "12/32" in why and "refused" in why, why
    with pytest.raises(AssertionError, match="denominator 32"):
        corpus_check.check_movement(conn, 12)


def check_a_metre_change_is_refused_by_name() -> None:
    """Reject fixture: a metre change is the other metre `check_piece` cannot judge."""
    conn = build(MovementSpec(movement=13, actuators=1, notes=4))
    conn.execute("INSERT INTO tMovementMetre (movement, at_tick, num, den) "
                 "VALUES (13, ?, 3, 4)", (_PPQ * 4,))
    assert "the metre changes 1 time(s)" in movement_metre_refusal(conn, 13)


def check_a_metre_the_checker_takes_is_not_refused() -> None:
    conn = build(MovementSpec(movement=14, actuators=2, notes=4, time_num=12, time_den=8))
    assert movement_metre_refusal(conn, 14) == ""
    assert metre_refusal((4, 4)) == "" and metre_refusal((2, 2)) == ""
