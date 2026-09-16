"""Falsifiable tests for the spun_pedal second voice: the drawn figure over a HELD pedal (the
pedal-prelude opening, prelude_break_plan.md B1b).

The bar is the one `spun_leapbass_test` drives: C major, common time, a 16th figure high (bar
extreme E6 = 88). Every check names a state the pedal must NOT produce -- a moving bass, a pitch off
its degree, a strike off the strong beats, a pedal crossed by its figure, a chord over it without its
pitch class -- so a regression to the held support's re-chosen consonance fails here.
"""
from fractions import Fraction
from functools import partial

import pytest

from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot
from common.domain_subject import GestureCell
from realizer.spun_pedal import _held_pedal, _render_spun_pedal_span
from realizer.spun_request import SecondVoiceRequest
from register.skeleton import key_pos_midi

_S: Fraction = Fraction(1, 16)
_LOW: int = 29
_HIGH: int = 89
_FIG: list[tuple[Fraction, Fraction, int, int]] = [
    (0 * _S, _S, 88, 3), (2 * _S, _S, 91, 5), (4 * _S, _S, 93, 6),
    (8 * _S, _S, 91, 5), (12 * _S, _S, 89, 4)]
# The bass seat: diatonic position 22 in the C frame -- 22 % 7 = 1, degree 2 (a D) -- so the tonic
# pedal is NOT the seat itself and the nearest-C choice is exercised (C one step under it, 21).
_BASE_POS: int = 22
_POS_MIDI = key_pos_midi("C")


def _request(*, prev_pos: int | None, bar_start: Fraction = Fraction(0),
             fig: list | None = None, metre: tuple[int, int] = (4, 4)) -> SecondVoiceRequest:
    bar_end = bar_start + Fraction(metre[0], metre[1])
    return SecondVoiceRequest(
        fig_notes=list(_FIG if fig is None else fig), base_pos=_BASE_POS, fig_is_upper=True,
        bar_start=bar_start, bar_end=bar_end, metre=metre,
        inst_low=_LOW, inst_high=_HIGH, prev_pos=prev_pos, pos_midi=_POS_MIDI,
        raised_pcs=frozenset(), quality_pcs=frozenset(), prev_fig=(), prev_sup=())


def check_the_pedal_sits_on_its_degree_nearest_the_seat_and_strikes_the_strong_beats():
    notes, pos = _held_pedal(_request(prev_pos=None), degree=1)
    assert pos % 7 == 0, "the tonic pedal's position is a degree-1 position"
    assert pos == _BASE_POS - 1, "the C next to the D seat, not an octave away"
    assert {m for _o, _d, m, _g in notes} == {_POS_MIDI(pos)}, "one pitch, held"
    assert [o for o, _d, _m, _g in notes] == [Fraction(0), Fraction(1, 2)], "struck on beats 1 and 3 in 4/4"
    assert sum(d for _o, d, _m, _g in notes) == Fraction(1), "held to the bar's end, no gap"
    assert all(g == 1 for _o, _d, _m, g in notes)


def check_the_pedal_never_moves_inside_its_span():
    """REJECTS a pedal re-seated per bar (the held support's behaviour): bar 2's seat moves and the
    pitch must not."""
    first, pos = _held_pedal(_request(prev_pos=None), degree=1)
    second, pos2 = _held_pedal(_request(prev_pos=pos, bar_start=Fraction(1)), degree=1)
    assert pos2 == pos and {m for _o, _d, m, _g in second} == {m for _o, _d, m, _g in first}


def check_a_compound_bar_is_struck_on_its_dotted_beats():
    notes, _pos = _held_pedal(_request(prev_pos=None, metre=(6, 8)), degree=1)
    assert [o for o, _d, _m, _g in notes] == [Fraction(0), Fraction(3, 8)]


def check_a_figure_that_sweeps_under_its_pedal_is_refused():
    """L004. REJECTS a pedal that sits above the lowest note of a soprano-led figure."""
    low_fig = [(0 * _S, _S, 40, 3), (4 * _S, _S, 91, 5)]
    _notes, pos = _held_pedal(_request(prev_pos=None), degree=1)
    with pytest.raises(AssertionError, match="crossed by the figure"):
        _held_pedal(_request(prev_pos=pos, bar_start=Fraction(1), fig=low_fig), degree=1)


def _slot(start: int, end: int, chord: frozenset[int], numeral: str) -> HarmonicSlot:
    return HarmonicSlot(start=Fraction(start), end=Fraction(end), local_key="C", function="T",
                        numeral=numeral, root_pc=min(chord), chord_pcs=chord,
                        raised_natural_pcs=frozenset(), is_dominant_prep=False)


def check_the_span_refuses_a_chord_without_the_pedal_pitch_class():
    """REJECTS a render that sounds the tonic pedal under V (G-B-D): the walk and the bloom/pivot
    skip must have kept every chord over the pedal a C chord. The refusal fires before any note is
    made, so no scoring is needed to reach it."""
    spec = FigurationSpec(
        start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 5),
        figure_family="spun_pedal", lead_role="soprano", pedal_degree=1,
        spun_cell=GestureCell(intervals=(1, 1, -2), durations=(1, 1, 1, 1)), elaborate=True)
    grid = HarmonicGrid(slots=(
        _slot(0, 1, frozenset({0, 4, 7}), "I"), _slot(1, 2, frozenset({7, 11, 2}), "V"),
        _slot(2, 3, frozenset({0, 4, 7}), "I")))
    with pytest.raises(AssertionError, match="without its pitch class"):
        _render_spun_pedal_span(spec, None, Fraction(1), (4, 4), grid)


def check_the_bound_pedal_is_a_second_voice():
    """The span renders it as `partial(_held_pedal, degree=...)`; the orchestrator calls it with the
    request alone."""
    notes, pos = partial(_held_pedal, degree=1)(_request(prev_pos=None))
    assert notes and isinstance(pos, int)
