"""The right hand's figure analysis (analysis.keyboard_texture; scarlatti_genre.md S2.7): the bar-pair tiers, the
shift in diatonic steps, the bar cell and the per-metre table, on hand-built figures."""
from fractions import Fraction

import pytest

from analysis.keyboard_texture import bar_cell, classify, diatonic_shift
from analysis.keyboard_texture_table import figure_table, movement_figures

_E: Fraction = Fraction(1, 8)
_BAR: Fraction = Fraction(3, 8)


def _fig(*pitches: int, step: Fraction = _E) -> tuple[tuple[Fraction, int], ...]:
    return tuple((i * step, p) for i, p in enumerate(pitches))


@pytest.mark.parametrize("prev, cur, tier", [
    (_fig(60, 62, 64), _fig(60, 62, 64), "exact"),
    (_fig(60, 62, 64), _fig(65, 67, 69), "transposed"),
    (_fig(60, 62, 64), _fig(62, 64, 65), "diatonic"),        # a sequence in the scale: 2+2 against 2+1
    (_fig(60, 62, 64), _fig(60, 65, 72), "contour"),          # the same directions, other sizes
    (_fig(60, 62, 64), _fig(64, 62, 60), "rhythm"),           # the same onsets, another shape
    (_fig(60, 62, 64), _fig(60, 62, step=Fraction(3, 16)), "new"),
])
def check_a_bar_pair_takes_the_closest_tier(prev, cur, tier) -> None:
    assert classify(prev=prev, cur=cur) == tier


def check_a_held_bar_is_refused_by_the_classifier() -> None:
    """MUST-REJECT: a one-onset bar holds and is never compared."""
    with pytest.raises(AssertionError, match="held bar"):
        classify(prev=_fig(60), cur=_fig(60, 62))


@pytest.mark.parametrize("semitones, steps", [(0, 0), (1, 1), (-2, -1), (3, 2), (-4, -2), (5, 3), (7, 4), (12, 7)])
def check_a_shift_is_counted_in_diatonic_steps(semitones: int, steps: int) -> None:
    assert diatonic_shift(semitones=semitones) == steps


def check_the_bar_cell_opens_on_the_downbeat_and_is_dyadic() -> None:
    assert bar_cell(figure=_fig(60, 62, 64), bar_length=_BAR) == (_E, _E, _E)
    assert bar_cell(figure=((Fraction(1, 16), 60), (_E, 62)), bar_length=_BAR) is None, "an off-beat opening"
    triplet = tuple((i * Fraction(1, 24), 60 + i) for i in range(9))
    assert bar_cell(figure=triplet, bar_length=_BAR) is None, "a tuplet is not on the dyadic grid"


def check_the_table_counts_the_restatement_chain_and_recurrence() -> None:
    """Four bars: a figure, its exact restatement, a sequence of it a step up, then a new figure that keeps the
    rhythm -- three compared pairs, two restated, the second after a restatement; the fourth bar's figure is new."""
    bars = {1: _fig(60, 62, 64), 2: _fig(60, 62, 64), 3: _fig(62, 64, 65), 4: _fig(64, 62, 60)}
    m = movement_figures(bars=bars, bar_length=_BAR)
    assert m.tiers == ("exact", "diatonic", "rhythm")
    assert m.after_restated == (None, True, True)
    assert m.shifts == (0, 1) and m.recurs == (False,) and m.rhythm_kept == (True,)
    table = figure_table([m])
    assert table["chain"] == {"after_restated": {"n": 2, "restated": 1}, "after_other": {"n": 0, "restated": 0}}
    assert table["cells"] == [{"cell": ["1/8", "1/8", "1/8"], "n": 4}]


def check_an_empty_metre_is_refused() -> None:
    """MUST-REJECT: no movement, nothing to mine -- never an empty table."""
    with pytest.raises(AssertionError, match="nothing to mine"):
        figure_table([])
