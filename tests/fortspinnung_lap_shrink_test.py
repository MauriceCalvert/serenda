"""The D006 asymmetry fixture #0123 demands: no two laps of a leg are byte-identical.

Each journey leg spun its key's wheel ``repeats`` times with only the seam tonic elided, so
laps 2 and 3 were note-for-note repeats of lap 1 -- same degrees, same figure, same floor.
An examiner-style review named it exactly: "if I removed this bar, would the piece lose
something necessary, or would it just be shorter?" For a verbatim lap the honest answer was
"just shorter".

Laps now SHRINK: every turn opens one station deeper than the last, so the leg spirals inward
toward its bend. That adds no harmonic material inside a leg -- the wheel's rigidity is the
design's point (prelude_planner_design.md section 3) -- it takes some away.
"""
import pytest

from figuration.fortspinnung.engine_library import EngineStep
from figuration.fortspinnung.plan import _MIN_LAP_STATIONS, _spin


def _circle(*degrees: int) -> tuple[EngineStep, ...]:
    return tuple(
        EngineStep(degree=d, bass=None, follow=False, seventh=False) for d in degrees)


def _degrees(circle: tuple[EngineStep, ...], repeats: int) -> list[int]:
    return [s.degree for s in _spin(circle, repeats)]


# The descending-fifths wheel: eight stations, closing on the degree it opens on.
_WHEEL: tuple[EngineStep, ...] = _circle(1, 4, 7, 3, 6, 2, 5, 1)
# A circle that does NOT close on its opening degree, so the seam elision does not apply.
_OPEN: tuple[EngineStep, ...] = _circle(1, 4, 5, 6, 2, 3)

# Three laps of the wheel, as the compiler must now spin them: whole, then one station in,
# then two. Written out rather than derived, so this file is a fixture and not a second copy
# of the implementation.
_WHEEL_LAPS_3: tuple[tuple[int, ...], ...] = (
    (1, 4, 7, 3, 6, 2, 5, 1),
    (4, 7, 3, 6, 2, 5, 1),
    (7, 3, 6, 2, 5, 1),
)


def check_the_wheel_spins_shrinking_laps():
    """The mechanism as a fixture: each lap opens one station deeper than the last, and the
    lengths fall 8, 7, 6. Falsifiable against any other shrink profile -- dropping from the
    END, dropping a fixed amount once, or not dropping at all."""
    assert _degrees(_WHEEL, 3) == [d for lap in _WHEEL_LAPS_3 for d in lap]
    assert [len(lap) for lap in _WHEEL_LAPS_3] == [8, 7, 6]


def check_no_two_laps_of_a_leg_are_identical():
    """THE D006 FIXTURE, stated as the shape it rejects: the old compiler produced
    ``circle + circle[1:] * (repeats - 1)``, whose laps 2 and 3 are equal note for note.
    That stream must not be what comes back, and the new one is strictly shorter."""
    verbatim: list[int] = (
        [s.degree for s in _WHEEL] + [s.degree for s in _WHEEL[1:]] * 2)
    assert verbatim[1:8] == verbatim[8:15], "the fixture must exhibit the old duplicate laps"
    spun: list[int] = _degrees(_WHEEL, 3)
    assert spun != verbatim
    assert len(spun) < len(verbatim)


def check_the_wheel_keeps_its_arrival_every_lap():
    """The shrink drops stations from the FRONT, so every lap still ENDS where the wheel
    ends -- the leg keeps its arrival and tightens only its approach. Falsifiable: dropping
    from the end would strip the arrival the bend aligns on."""
    for lap in _WHEEL_LAPS_3:
        assert lap[-1] == _WHEEL[-1].degree, lap


def check_a_single_lap_is_the_bare_circle():
    """One repeat is the circle itself -- the shrink has nothing to shrink. Falsifiable: an
    off-by-one that elided or dropped a station here would shorten a one-lap leg."""
    assert _degrees(_WHEEL, 1) == [s.degree for s in _WHEEL]


def check_a_circle_that_does_not_close_on_its_opening_keeps_its_first_station():
    """The seam elision is the FIRST station of the same drop, and applies only where the
    circle closes on the degree it opens on. An open circle keeps its whole second lap and
    shrinks from the third. Falsifiable: eliding unconditionally loses a real chord here."""
    assert _degrees(_OPEN, 3) == [1, 4, 5, 6, 2, 3] + [1, 4, 5, 6, 2, 3] + [4, 5, 6, 2, 3]


def check_more_laps_than_the_wheel_can_shrink_through_is_refused():
    """A leg cannot spin more distinct laps than the wheel has stations to give up; asking
    is a PLAN error and the compile says so, rather than silently repeating a fragment.
    Falsifiable: a clamped implementation returns duplicate laps instead of raising."""
    with pytest.raises(AssertionError, match="distinct laps"):
        _spin(_WHEEL, 8)


def check_the_deepest_accepted_lap_is_still_a_turn_of_the_wheel():
    """The floor is what that refusal protects. Five laps of an eight-station wheel is the
    most it will accept, and the shortest is 8 - 4 = 4 stations -- still a turn, never a
    two-chord fragment. Falsifiable: lowering the floor admits a longer, thinner tail."""
    total: int = len(_degrees(_WHEEL, 5))
    assert total == 8 + 7 + 6 + 5 + 4
    assert total - len(_degrees(_WHEEL, 4)) >= _MIN_LAP_STATIONS
