"""The analysis grid is derived from the notated origin, not read off the notes (#0225).

Each check that matters asserts the two anchors DISAGREE on its fixture, so a fixture that
stopped discriminating fails loudly instead of passing vacuously -- the shape `af2d67c6`'s
own checks used, and the reason its suite could stay green while the defect shipped.
"""
from fractions import Fraction

import pytest

from analysis.io.canonical_grid import movement_grid, rotation
from analysis.io.canonical_reader import load_movement
from tests.analysis.analysis_slice_fixture import MovementSpec, build

_PPQ = 480
_WHOLE = _PPQ * 4
_QUAVER = _PPQ // 2          # the leading rest in the anacrusis fixtures


def _upbeat() -> MovementSpec:
    """A movement whose bar 1 begins a quaver before its first note sounds."""
    return MovementSpec(movement=7, actuators=1, notes=4,
                        origin_tick=0, first_tick=_QUAVER)


def check_offset_is_measured_from_the_notated_origin_not_the_first_note() -> None:
    conn = build(_upbeat())
    stored = conn.execute(
        "SELECT rawOffset FROM tNote ORDER BY onset_tick LIMIT 1").fetchone()[0]
    derived = movement_grid(conn, 7).offset(onset_tick=_QUAVER)
    assert derived == Fraction(_QUAVER, _WHOLE), derived
    # The fixture must still discriminate: if the stored grid ever agreed, this check
    # would pass without testing anything.
    assert float(derived) != stored, (
        f"fixture no longer reproduces the #0225 rotation: stored {stored} already equals "
        f"the derived {derived}, so this check can no longer fail against a first-note anchor")


def check_bar_and_beat_place_the_upbeat_note_off_the_downbeat() -> None:
    conn = build(_upbeat())
    bar, beat = movement_grid(conn, 7).bar_beat(onset_tick=_QUAVER)
    assert (bar, beat) == (1, Fraction(3, 2)), (bar, beat)
    stored = conn.execute(
        "SELECT bar, beat FROM tNote ORDER BY onset_tick LIMIT 1").fetchone()
    assert (stored[0], stored[1]) == (1, 1.0), stored   # the defect, reproduced


def check_a_downbeat_opening_movement_is_unaffected() -> None:
    """The negative case: where the anchors coincide, deriving changes nothing."""
    conn = build(MovementSpec(movement=8, actuators=1, notes=4))
    grid = movement_grid(conn, 8)
    assert grid.offset(onset_tick=0) == Fraction(0)
    assert grid.bar_beat(onset_tick=0) == (1, Fraction(1))
    assert rotation(conn, 8) == Fraction(0)


def check_rotation_reports_how_far_the_stored_grid_is_displaced() -> None:
    conn = build(_upbeat())
    assert rotation(conn, 7) == Fraction(_QUAVER, _WHOLE) == Fraction(1, 8)


def check_the_loader_serves_the_derived_grid() -> None:
    conn = build(_upbeat())
    first = load_movement(conn, 7).rows[0]
    assert (first.bar, first.beat) == (1, 1.5), (first.bar, first.beat)
    assert first.offset == pytest.approx(0.125)


def check_a_note_before_the_origin_is_refused() -> None:
    """Reject fixture: an origin AFTER the first note is this defect inverted, and the
    certify field rule is what should have caught it -- so the reader says so."""
    conn = build(MovementSpec(movement=9, actuators=1, notes=2,
                              origin_tick=_WHOLE, first_tick=0))
    with pytest.raises(AssertionError, match="precedes the movement's notated origin"):
        movement_grid(conn, 9).offset(onset_tick=0)


def check_an_unusable_metre_is_refused_with_the_fix() -> None:
    """Reject fixture: no metre means no grid, and never a (4, 4) guess."""
    conn = build(MovementSpec(movement=10, time_num=None, time_den=None,
                              metre_authority="none", barred=False))
    with pytest.raises(AssertionError, match="metre map is unusable"):
        movement_grid(conn, 10)
