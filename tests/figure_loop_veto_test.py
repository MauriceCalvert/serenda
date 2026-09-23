"""The pedal tail never closes a figure loop (episode_renderer_v2.md S4.6a).

One definition of the hard loop -- `checker.repetition_scan.closes_figure_loop` -- read by the
checker's rule and by the single-voice solve, which refuses to write it when the pedal tail asks."""
from __future__ import annotations

from fractions import Fraction

import pytest

from checker.repetition_scan import closes_figure_loop, figure_loop_periods
from episode.episode_solver import EpisodeKnot, solve_episode_voice

_S: Fraction = Fraction(1, 16)
_G5: int = 4          # pitch level of the fifth degree in the solve frame (degree 1 at level 0)


def _stream(pitches: list[int], duration: Fraction = _S) -> list[tuple[int, Fraction]]:
    return [(p, duration) for p in pitches]


# ---------------------------------------------------------------------------
# The definition
# ---------------------------------------------------------------------------


def check_three_copies_of_a_three_pitch_cell_close_a_loop() -> None:
    """G F E three times: the hard fault the checker calls at any span."""
    assert closes_figure_loop(symbols=_stream([4, 3, 2] * 3), period=3)
    assert closes_figure_loop(symbols=_stream([0, 1] + [4, 3, 2] * 3), period=3), "the LAST copies"


def check_two_copies_are_not_a_loop() -> None:
    assert not closes_figure_loop(symbols=_stream([4, 3, 2] * 2), period=3)


def check_a_two_pitch_oscillation_is_the_checkers_alone() -> None:
    """A trill or a bariolage counts only across three bars, which a pedal tail never spans."""
    assert not closes_figure_loop(symbols=_stream([4, 3] * 4), period=2)


def check_a_changed_duration_breaks_the_copy() -> None:
    """The copies are (pitch, duration) symbols, as in `literal_runs`."""
    symbols = _stream([4, 3, 2] * 3)
    symbols[4] = (3, Fraction(1, 8))
    assert not closes_figure_loop(symbols=symbols, period=3)


def check_a_period_of_one_is_refused() -> None:
    """MUST REJECT: a period of one is a pedal, which the checker exempts."""
    with pytest.raises(AssertionError, match="pedal"):
        closes_figure_loop(symbols=_stream([4] * 6), period=1)


# ---------------------------------------------------------------------------
# The solve
# ---------------------------------------------------------------------------


def _loops(pitch_levels: tuple[int, ...]) -> list[tuple[int, int]]:
    """Every (end index, period) at which the line closes a figure loop."""
    symbols = _stream(list(pitch_levels))
    return [(i, p) for i in range(len(symbols)) for p in figure_loop_periods(length=i + 1)
            if closes_figure_loop(symbols=symbols[:i + 1], period=p)]


def _static_gap(*, forbid: bool) -> tuple[int, ...]:
    """A pedal tail's shape: sixteenths over a static gap, opening and closing on the same pitch,
    late in the phrase (where every note near the target earns the cadence reward), its figure
    tiles' boundaries snapped back to that pitch -- the soft targets that could not bind (the parked
    `s/prep-loop2` diagnosis: four figure sequences all sounded one cell)."""
    notes: int = 13
    targets: list[int | None] = [_G5 if i % 3 == 0 else None for i in range(notes)]
    result = solve_episode_voice(
        rhythm_grid=[(i * _S, _S) for i in range(notes)],
        knots=[EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=_G5),
               EpisodeKnot(onset=(notes - 1) * _S, degree=5, pitch_level=_G5)],
        existing_voice=None, pl_low=-3, pl_high=11, opening_degree=1, metre=(4, 4),
        mode="major", phrase_position_start=0.8, phrase_position_end=1.0,
        figure_targets=targets, forbid_figure_loops=forbid)
    assert result is not None
    return result.pitch_levels


def check_the_static_gap_loops_without_the_veto() -> None:
    """The fault, reproduced: the cheapest line over a static gap IS a figure loop. (If this ever
    stops looping, the fixture no longer exercises the veto -- not a pass.)"""
    assert _loops(_static_gap(forbid=False)), _static_gap(forbid=False)


def check_the_veto_writes_no_figure_loop() -> None:
    line = _static_gap(forbid=True)
    assert line[0] == line[-1] == _G5, line
    assert not _loops(line), line
