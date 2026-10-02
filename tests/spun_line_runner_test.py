"""planner.spun_line_runner.RunnerLine.treated and the co-run's struck note (A3b.3, design revision 5 S1 item 3).

A runner note approached AND left by step is its own passing or neighbour note: the co-run's `attack` spares it
(`spun_line_problem._struck` hands the treatment with the pitch), because that dissonance is the figure's, resolved in
the figure.

MUST REJECT: a note left by leap read as treated; a note approached by leap read as treated; the line's first or last
note read as treated (a missing neighbour is no step); `treated` asked of an onset nothing attacks; a passing note's
struck pitch handed to the co-run without its treatment.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from planner.spun_line_problem import _struck
from planner.spun_line_runner import RunnerLine
from tests.spun_window_fixture import a_spun_window, an_onset

_S = Fraction(1, 16)


def _line(pitches: tuple[int, ...]) -> RunnerLine:
    return RunnerLine([(i * _S, _S, p) for i, p in enumerate(pitches)])


def check_a_passing_and_a_neighbour_note_are_treated() -> None:
    line = _line((72, 74, 76, 74, 79))
    assert line.treated(_S) and line.treated(2 * _S), "74 passing (72-74-76), 76 a neighbour (74-76-74)"
    assert not line.treated(3 * _S), "74 left by leap to 79"


def check_a_note_approached_by_leap_is_untreated() -> None:
    assert not _line((67, 74, 72)).treated(_S)


def check_the_ends_are_untreated() -> None:
    line = _line((72, 74, 76))
    assert not line.treated(Fraction(0)) and not line.treated(2 * _S)


def check_treated_reads_an_attacked_note_only() -> None:
    with pytest.raises(AssertionError, match="no attack at"):
        _line((72, 74, 76)).treated(_S / 2)


def check_the_corun_reads_no_struck_note_where_the_runner_treats_its_own() -> None:
    line = _line((72, 74, 76, 74, 79))
    window = a_spun_window()
    onsets = tuple(replace(an_onset(window=window, fig_midi=74), onset=k * _S) for k in range(5))
    assert _struck(onsets=onsets, run=line) == [(72, False), (74, True), (76, True), (74, False), (79, False)]
