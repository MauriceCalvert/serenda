"""The second voice reads the figure AS IT SOUNDS (`spun_vertical.sounding_figure`, harmonic_journey_spine.md S9):
under an applied dominant the window's slot raises natural pitch classes (`WindowChord.raised_pcs`), and the
consonance and the semitone rubs a second voice is ranked by are measured against the raised notes.

The case is Bob's BLOCKER on arch Dm/1003 bar 4: V/v (E major) in D minor raises G and Bb; the figure WRITTEN Bb4
sounds B4, and the bass C3 under it rubs a semitone it was never charged for. Must-reject first (E007): a natural
reading of that window misses the rub; a slot that raises nothing leaves the figure as written.
"""
from fractions import Fraction

from realizer.spun_vertical import sounding_figure, sustained_onset
from tests.spun_window_fixture import a_spun_window

_Q: Fraction = Fraction(1, 4)
_RAISED: frozenset[int] = frozenset({7, 10})          # G and Bb, raised under V/v of D minor (E G# B)
_FIGURE = ((Fraction(0), _Q, 68 - 1, 0), (_Q, _Q, 71 - 1, 0), (2 * _Q, _Q, 76, 0))   # written G4, Bb4, E5
_C: int = 0


def _onset(raised: frozenset[int]):
    window = a_spun_window(runner_notes=_FIGURE, raised_pcs=raised, chord_pcs=frozenset({4, 8, 11}))
    return sustained_onset(window, 1, [Fraction(0), _Q, 2 * _Q])


def check_the_figure_sounds_its_raised_notes() -> None:
    window = a_spun_window(runner_notes=_FIGURE, raised_pcs=_RAISED)
    assert [m for _o, _d, m, _g in sounding_figure(window)] == [68, 71, 76]      # G#4, B4, E5
    assert [m for _o, _d, m, _g in window.runner_notes] == [67, 70, 76]          # the window keeps them as written


def check_the_onset_hears_the_raised_note_and_its_rub() -> None:
    onset = _onset(_RAISED)
    assert onset.fig_midi == 71                                                   # B4, not the written Bb4
    assert _C in onset.rub_pcs                                                    # C rubs a semitone against B


def check_a_natural_reading_would_miss_the_rub() -> None:
    """REJECT half: with no raise the same figure is read as written -- Bb4, against which C is no semitone."""
    onset = _onset(frozenset())
    assert onset.fig_midi == 70 and _C not in onset.rub_pcs
