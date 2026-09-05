"""The INFERRED harmonic grid (spec S3.2).

The grid the free bass, the checker and the close all read is now the harmony the strict pair
ALREADY SOUNDS, read off it per beat -- not a declared ground the piece contradicts. It stays in the
home key: the applied-dominant declaration that once rode on it was dropped by operator ruling
2026-09-05 (canon_breathing_solution.md, "Scope ruling").
"""

from fractions import Fraction

import pytest

from canon.canon_grid_infer import infer_grid, inferred_unit_length
from common.domain import CadenceSpec
from theory.grid_harmony import slot_at
from weave.weave_note import Placed

_Q = Fraction(1, 4)
_BAR = Fraction(1)


def _placed(pitch: int, onset: Fraction, duration: Fraction = _Q, voice: int = 0) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1,
                  role="dux", prov="test")


# ---- the unit ---------------------------------------------------------------------------------

def check_the_inferred_unit_is_the_metre_s_own_beat() -> None:
    assert inferred_unit_length(name="beat", metre=(4, 4)) == _Q
    assert inferred_unit_length(name="beat", metre=(12, 8)) == Fraction(3, 8)   # a DOTTED beat
    assert inferred_unit_length(name="half_bar", metre=(4, 4)) == Fraction(1, 2)
    assert inferred_unit_length(name="bar", metre=(3, 4)) == Fraction(3, 4)


def check_an_unknown_inferred_unit_refuses() -> None:
    with pytest.raises(AssertionError, match="must be 'beat', 'half_bar' or 'bar'"):
        inferred_unit_length(name="crotchet", metre=(4, 4))


# ---- the body reading -------------------------------------------------------------------------

def _one_bar_pair() -> list[Placed]:
    """One bar of 4/4 the pair spells I - V - I - I: C+E, G+B, C+E, C+E."""
    return [
        _placed(60, Fraction(0)), _placed(64, Fraction(0), voice=1),
        _placed(67, _Q), _placed(71, _Q, voice=1),
        _placed(60, Fraction(1, 2)), _placed(64, Fraction(1, 2), voice=1),
        _placed(60, Fraction(3, 4)), _placed(64, Fraction(3, 4), voice=1),
    ]


def check_the_grid_reads_the_numerals_the_pair_spells() -> None:
    grid = infer_grid(placed=_one_bar_pair(), key="C", unit=_Q, metre=(4, 4), body_end=_BAR,
                      cadences=[], total=_BAR)
    assert [s.numeral for s in grid.slots] == ["I", "V", "I", "I"]
    assert len(grid.slots) == 4


def check_a_window_in_which_neither_voice_sounds_inherits() -> None:
    """Both voices resting is not a chord change: the harmony holds while they breathe."""
    placed = [p for p in _one_bar_pair() if p.onset != Fraction(1, 2)]
    grid = infer_grid(placed=placed, key="C", unit=_Q, metre=(4, 4), body_end=_BAR, cadences=[],
                      total=_BAR)
    assert [s.numeral for s in grid.slots] == ["I", "V", "V", "I"]


def check_a_silent_opening_window_refuses() -> None:
    """The leader states the subject from the body's first instant; an empty first window means the
    solved pair is wrong, and there is nothing to inherit."""
    late = [_placed(60, _Q), _placed(64, _Q, voice=1)]
    with pytest.raises(AssertionError, match="carries no sounding note"):
        infer_grid(placed=late, key="C", unit=_Q, metre=(4, 4), body_end=_BAR, cadences=[],
                   total=_BAR)


def check_the_close_s_bars_take_the_cadence_s_own_harmony() -> None:
    """The close is composed OUTSIDE the canon (`close_append`), so its harmony is the cadence's."""
    cadence = CadenceSpec(bar=3, bars=2, cadence_type="PAC", local_key="C", suspension=None,
                          octaves={})
    grid = infer_grid(placed=_one_bar_pair(), key="C", unit=_Q, metre=(4, 4), body_end=_BAR,
                      cadences=[cadence], total=Fraction(3))
    assert grid.slots[0].start == 0 and grid.slots[-1].end == Fraction(3)
    assert all(a.end == b.start for a, b in zip(grid.slots, grid.slots[1:]))
    assert slot_at(grid=grid, onset=Fraction(2, 1)).function == "D"      # the cadence's dominant


def check_a_minor_degree_five_before_a_tonic_carries_its_leading_tone() -> None:
    """The B2 rule rides in with the resolve pass: a functioning dominant declares the raise, which
    is the channel the free bass's accidental sounds through."""
    placed = [_placed(64, Fraction(0)), _placed(59, Fraction(0), voice=1),   # E + B  -> V of Am
              _placed(57, _Q), _placed(60, _Q, voice=1)]                     # A + C  -> i
    grid = infer_grid(placed=placed, key="Am", unit=_Q, metre=(4, 4), body_end=Fraction(1, 2),
                      cadences=[], total=Fraction(1, 2))
    assert grid.slots[0].numeral == "V" and grid.slots[0].raised_natural_pcs


def check_the_body_stays_in_the_home_key() -> None:
    """No slot of the inferred body carries a secondary target: harmonic travel in the accompanied
    canon was dropped by ruling, so the grid declares nothing the home key does not own."""
    grid = infer_grid(placed=_one_bar_pair(), key="C", unit=_Q, metre=(4, 4), body_end=_BAR,
                      cadences=[], total=_BAR)
    assert all(s.local_key == "C" and "/" not in s.numeral for s in grid.slots)
