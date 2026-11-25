"""Over a breath's approach no second-voice onset finer than the approach (`realizer.spun_approach_grid`, M1w C3 S5.4).

Must-rejects: a sixteenth onset kept over a quaver approach; an onset outside [P, t) removed.
"""
from fractions import Fraction
from types import SimpleNamespace

from realizer.spun_approach_grid import approach_grid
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
