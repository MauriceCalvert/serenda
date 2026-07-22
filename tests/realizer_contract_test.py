"""The construction-contract reject fixtures (recipe_driven_realizer.md S4.8, E007/E004).

`assert_run_realizes` is the falsifiable inverse of figure_shapes.classify; a validator that never
rejects proves nothing (E007), so every branch ships a fixture it MUST reject: an all-step
'arpeggio' (re-DETECTs F.scale), an osc-two-back 'arpeggio' (re-DETECTs F.osc_axis), a leaping
'scale', a reversing 'scale', a drone 'hold' in the figuration band, and a strong-beat non-chord
tone (R.metricConsonance). The positive fixtures confirm a clean run passes.
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from realizer.realize_contract import assert_run_realizes

_METRE = (4, 4)
_C_TONIC = HarmonicSlot(
    start=Fraction(0), end=Fraction(1), local_key="C", function="T", numeral="I",
    root_pc=0, chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
)


def _run(midis, denom=16, start=Fraction(0)):
    """RawNotes at 1/denom from *start* (degree field is cosmetic here)."""
    grain = Fraction(1, denom)
    return [(start + i * grain, grain, m, 1) for i, m in enumerate(midis)]


def _assert(figure, notes):
    assert_run_realizes(figure=figure, bar_notes=notes, slot=_C_TONIC, metre=_METRE)


# ---- positive (technical) ---------------------------------------------------------------

def check_clean_arpeggio_passes():
    _assert("broken_chord", _run([60, 64, 67, 72]))       # C E G C', chord-tone leaps, osc-clean


def check_clean_oscillate_passes():
    _assert("oscillate", _run([60, 67, 60, 67]))          # C/G bariolage, axis recurs (osc_mask hot)


# ---- reject fixtures (technical / musical) ----------------------------------------------

def check_all_step_arpeggio_is_rejected():
    with pytest.raises(AssertionError):                   # C D E F -- steps, re-DETECTs F.scale
        _assert("broken_chord", _run([60, 62, 64, 65]))


def check_osc_two_back_arpeggio_is_rejected():
    with pytest.raises(AssertionError):                   # C E C E -- osc_mask hot, re-DETECTs F.osc_axis
        _assert("broken_chord", _run([60, 64, 60, 64]))


def check_leaping_scale_is_rejected():
    with pytest.raises(AssertionError):                   # C E G -- leaps, not a scale
        _assert("scale", _run([60, 64, 67]))


def check_reversing_scale_is_rejected():
    with pytest.raises(AssertionError):                   # C D C -- reverses direction
        _assert("scale", _run([60, 62, 60]))


def check_drone_hold_in_the_figuration_band_is_rejected():
    with pytest.raises(AssertionError):                   # a 1/8 'hold' is not the sustained frame
        _assert("hold", _run([60, 60, 60], denom=8))


def check_strong_beat_non_chord_tone_is_rejected():
    with pytest.raises(AssertionError):                   # a 1/2 D on the downbeat (R.metricConsonance)
        _assert("hold", [(Fraction(0), Fraction(1, 2), 62, 2)])


def check_cold_oscillate_is_rejected():
    with pytest.raises(AssertionError):                   # C E G C' -- no axis recurrence (osc_mask cold)
        _assert("oscillate", _run([60, 64, 67, 72]))
