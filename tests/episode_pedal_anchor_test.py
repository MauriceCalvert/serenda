"""The dominant pedal's octave (episode.render_seams._pedal_anchor, #0438).

An episode band is a register target at least a fifth wide, not an octave, so it need not hold the pedal's
pitch class. The pedal keeps the lowest octave a band holds, and a band that omits it seats the pedal where the
episode's octave authority seats any omitted pitch: nearest the band. The instrument compass is never crossed.
"""
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_episode_spec, a_grid, a_instrument, a_scoring, a_slot
from episode.render_seams import _pedal_anchor
from theory.harmony import MAJOR_SCALE_ST, diatonic_pos_to_midi

_E_MAJOR_ROOT_PC: int = 4


def _pedal_midi(*, register: tuple[int, int], bass_low: int = 29) -> int:
    scoring = a_scoring(assignments={
        0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
        1: a_instrument(name="lh", sounding_low=bass_low, sounding_high=65),
    })
    spec = a_episode_spec(from_key="E", to_key="E", register={0: (64, 84), 1: register})
    grid = a_grid(slots=(a_slot(local_key="E", root_pc=_E_MAJOR_ROOT_PC, end=Fraction(4)),))
    degree, octave = _pedal_anchor(spec=spec, key="E", span_start=Fraction(0), follower_voice=1,
                                   harmonic_grid=grid, scoring=scoring)
    assert degree == 5
    return diatonic_pos_to_midi(pos=octave * 7 + degree - 1, root_pc=_E_MAJOR_ROOT_PC, scale=MAJOR_SCALE_ST)


def check_a_band_holding_the_pedal_keeps_its_lowest_octave() -> None:
    """B2 (47) and B3 (59) both sit in 40..62: the pedal takes the lower, as it always did."""
    assert _pedal_midi(register=(40, 62)) == 47


def check_a_band_narrower_than_an_octave_still_seats_the_pedal() -> None:
    """REJECT the former refusal (E/1126): 48..58 holds no B. The pedal seats a semitone outside it,
    at B2 (47) or B3 (59), the two equally near; the tie goes to the lower octave."""
    assert _pedal_midi(register=(48, 58)) == 47


def check_the_compass_bounds_the_pedal_seat() -> None:
    """With the compass floored at 48, B2 (47) is not a candidate: the pedal seats at B3 (59). Taking the
    tie-break first and refusing afterwards would reject a band that holds a legal seat."""
    assert _pedal_midi(register=(48, 58), bass_low=48) == 59


def check_a_pedal_no_compass_octave_reaches_is_refused() -> None:
    """A compass 48..58 holds no B at all: the seat refuses rather than sounding a note the instrument lacks."""
    scoring = a_scoring(assignments={
        0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
        1: a_instrument(name="lh", sounding_low=48, sounding_high=58),
    })
    spec = a_episode_spec(from_key="E", to_key="E", register={0: (64, 84), 1: (48, 58)})
    grid = a_grid(slots=(a_slot(local_key="E", root_pc=_E_MAJOR_ROOT_PC, end=Fraction(4)),))
    with pytest.raises(AssertionError, match="no octave inside the lh compass"):
        _pedal_anchor(spec=spec, key="E", span_start=Fraction(0), follower_voice=1, harmonic_grid=grid,
                      scoring=scoring)
