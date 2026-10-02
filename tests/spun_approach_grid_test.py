"""Over a breath's approach no second-voice onset finer than the approach (`realizer.spun_approach_grid`, M1w C3 S5.4),
and the leaping bass's drawn bar (`realizer.spun_leapbass.drawn_onsets` / `drawn_onset` / `drawn_move`, C3 S6.3).

Must-rejects: a sixteenth onset kept over a quaver approach; an onset outside [P, t) removed; a drawn window whose
first onset is not struck; a detached onset sounding its whole gap; the unit's first move read as a gesture.
"""
from fractions import Fraction
from types import SimpleNamespace

from common.domain_leapbass import BassOnset
from realizer.spun_approach_grid import approach_grid
from realizer.spun_leapbass import drawn_move, drawn_onset, drawn_onsets
from tests.spun_window_fixture import a_spun_window

_SIX = Fraction(1, 16)


def _breathing_window() -> object:
    breath = SimpleNamespace(approach=Fraction(1, 2), landing=Fraction(3, 4))
    touch = SimpleNamespace(breath=breath, approach_rhythm=(Fraction(1, 8), Fraction(1, 8)))
    window = a_spun_window()
    return SimpleNamespace(**{**window.__dict__, "breath": touch})


def check_the_approach_keeps_only_its_own_grid() -> None:
    onsets = [i * _SIX for i in range(16)]
    kept = approach_grid(window=_breathing_window(), onsets=onsets)
    inside = [o for o in kept if Fraction(1, 2) <= o < Fraction(3, 4)]
    assert inside == [Fraction(1, 2), Fraction(5, 8)]
    assert [o for o in kept if not Fraction(1, 2) <= o < Fraction(3, 4)] == [
        o for o in onsets if not Fraction(1, 2) <= o < Fraction(3, 4)]


def check_off_a_breath_every_onset_is_kept() -> None:
    onsets = [i * _SIX for i in range(16)]
    assert approach_grid(window=a_spun_window(), onsets=onsets) == onsets


_BAR = (BassOnset(slot=2, detached=False, move=None), BassOnset(slot=8, detached=True, move=-5),
        BassOnset(slot=12, detached=False, move=7))


def check_the_drawn_window_strikes_its_first_onset() -> None:
    window = a_spun_window(bass=_BAR, runner_notes=((Fraction(0), Fraction(1), 72, 1),))
    assert drawn_onsets(window) == [Fraction(0), Fraction(1, 8), Fraction(1, 2), Fraction(3, 4)]


def check_a_detached_onset_sounds_half_its_gap() -> None:
    window = a_spun_window(bass=_BAR, runner_notes=((Fraction(0), Fraction(1), 72, 1),))
    onsets = drawn_onsets(window)
    held, detached = drawn_onset(window, 1, onsets), drawn_onset(window, 2, onsets)
    assert held.end == Fraction(1, 2)
    assert detached.end == Fraction(5, 8)


def check_the_contour_skips_the_units_first_move_and_the_added_onset() -> None:
    window = a_spun_window(bass=_BAR, runner_notes=((Fraction(0), Fraction(1), 72, 1),))
    onsets = drawn_onsets(window)
    moves = [drawn_move(drawn_onset(window, j, onsets)) for j in range(len(onsets))]
    assert moves == [None, None, -5, 7]
