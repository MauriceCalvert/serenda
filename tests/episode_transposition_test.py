"""Where an episode repetition is transposed (W6 section 3.1, `common.episode_transposition`).

A same-key D.sequence panel repeats ONE unit (a bar, or a statement's own bars) at ONE interval;
statements inside a unit share its transposition. The folded fifth alternates with its octave
complement to hold its register, as Bach's line does (`tools/probe_sequence_line_step.py`).
Every check here is authored; nothing is compared with past output (E008).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from common.episode_transposition import rep_transposition, sequence_offset, unit_bars
from common.testing.dto_builders import a_episode_spec
from episode.render_grids_pitch import _transpose_voice

_BAR: Fraction = Fraction(1)
_QUARTER: Fraction = Fraction(1, 4)


def check_a_step_of_one_or_two_moves_every_unit() -> None:
    assert [sequence_offset(step=-1, unit=u) for u in range(5)] == [0, -1, -2, -3, -4]
    assert [sequence_offset(step=2, unit=u) for u in range(3)] == [0, 2, 4]


def check_a_falling_fifth_alternates_with_its_complement() -> None:
    """+3 (a root falling a fifth, folded) moves the line up a fourth or down a fifth, whichever
    stays nearer home: the even units descend by a step."""
    assert [sequence_offset(step=3, unit=u) for u in range(6)] == [0, 3, -1, 2, -2, 1]
    assert [sequence_offset(step=-3, unit=u) for u in range(6)] == [0, -3, 1, -2, 2, -1]


def check_an_unfolded_step_is_refused() -> None:
    """MUST-REJECT: the table carries folded steps; a fourth would be an unfolded one."""
    with pytest.raises(AssertionError, match="FOLDED"):
        sequence_offset(step=4, unit=1)


def check_a_negative_unit_is_refused() -> None:
    with pytest.raises(AssertionError, match="never negative"):
        sequence_offset(step=1, unit=-1)


def check_the_unit_is_a_bar_or_a_statements_own_bars() -> None:
    assert unit_bars(statement_span=_QUARTER, bar_length=_BAR) == 1
    assert unit_bars(statement_span=_BAR, bar_length=_BAR) == 1
    assert unit_bars(statement_span=Fraction(3, 2), bar_length=_BAR) == 2


def check_off_a_sequence_the_transposition_is_the_per_rep_drift() -> None:
    spec = a_episode_spec(transposition_interval=-1, pl_offset=2)
    assert rep_transposition(
        spec=spec, rep=3, onset=Fraction(0), statement_span=_QUARTER, bar_length=_BAR) == -1


def check_statements_inside_one_bar_share_its_transposition() -> None:
    """Episode at bar 5, four bars, step -1, quarter statements: reps 0-3 sit in bar 5 at 0, reps
    4-7 in bar 6 at -1, and rep 8 in bar 7 at -2 -- never -1 per statement."""
    spec = replace(a_episode_spec(start_bar=5, bars=4, from_key="C", to_key="C",
                                  transposition_interval=0), sequence_step=-1)
    onset0: Fraction = Fraction(4)
    got = [rep_transposition(spec=spec, rep=r, onset=onset0 + r * _QUARTER,
                             statement_span=_QUARTER, bar_length=_BAR) for r in range(9)]
    assert got == [0, 0, 0, 0, -1, -1, -1, -1, -2]


def _positions(degrees: tuple[int, ...], pls: tuple[int, ...], octave: int) -> list[int]:
    """Where a voice's notes SOUND, the way every realiser places them: the anchor octave, the
    opening degree, and each note's pitch level relative to it."""
    return [octave * 7 + (degrees[0] - 1) + pl for pl in pls]


@pytest.mark.parametrize("steps", [-3, -1, 1, 2, 4])
def check_a_transposed_voice_sounds_every_note_the_step_away(steps: int) -> None:
    """MUST-REJECT the double shift: moving the opening degree AND the pitch levels put each note
    2 x steps away while its degree claimed one step (W6 section 3.1)."""
    degrees: tuple[int, ...] = (3, 4, 5, 4)
    pls: tuple[int, ...] = (0, 1, 2, 1)
    new_degrees, new_pls = _transpose_voice(degrees=degrees, pitch_levels=pls, diatonic_steps=steps)
    before = _positions(degrees, pls, octave=4)
    # The transposed opening may wrap into the next octave; the anchor octave absorbs it.
    wrap: int = (degrees[0] - 1 + steps) // 7
    after = _positions(new_degrees, new_pls, octave=4 + wrap)
    assert [a - b for a, b in zip(after, before)] == [steps] * len(pls)
    # And every sounded note carries the degree the transposed line declares.
    assert [(p % 7) + 1 for p in after] == list(new_degrees)


def check_a_repetition_outside_its_episode_is_refused() -> None:
    """MUST-REJECT: a repetition opening past the panel's bars has no unit to sit in."""
    spec = replace(a_episode_spec(start_bar=1, bars=2, from_key="C", to_key="C",
                                  transposition_interval=0), sequence_step=1)
    with pytest.raises(AssertionError, match="outside the episode"):
        rep_transposition(spec=spec, rep=9, onset=Fraction(2), statement_span=_QUARTER,
                          bar_length=_BAR)
