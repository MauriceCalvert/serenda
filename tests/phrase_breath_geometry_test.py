"""planner.phrase_breath_geometry: the breath's geometry in time (the BR design's S4.1), the ten rows of its resolved
table EXACTLY (each row's span, landing beat and release written out by hand from the table), and the fixtures S4.1
refuses. A plain breath over a whole-bar last window; the thinning and full commas where the table says so.
E008: no past output.
"""
from fractions import Fraction

import pytest

from common.constants_breath import BREATH_TIER_COMMA, BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from planner.phrase_breath_geometry import assert_release, assert_span, landing_of, release_of, span_of
from theory.metre import bar_length
from theory.tempo_notation import felt_beat_length

_Q, _E, _DQ, _DE, _S, _M = (Fraction(1, 4), Fraction(1, 8), Fraction(3, 8), Fraction(3, 16), Fraction(1, 16),
                            Fraction(1, 2))

# (metre, tempo, felt beat, span S, landing beat in the notated metre, release R) -- S4.1's resolved table.
_ROWS = [
    ((4, 4), 93, _Q, 2 * _Q, Fraction(3), _E),
    ((3, 4), 93, _Q, 2 * _Q, Fraction(2), _E),
    ((6, 8), 132, _DQ, 2 * _DQ, Fraction(1), _DE),
    ((4, 4), 59, _Q, 2 * _Q, Fraction(3), _E),
    ((3, 4), 59, _Q, 2 * _Q, Fraction(2), _E),
    ((2, 4), 59, _Q, _Q, Fraction(2), _S),
    ((2, 2), 64, _M, _M, Fraction(2), _E),
    ((6, 8), 84, _DQ, _DQ, Fraction(4), _E),
    ((9, 8), 84, _DQ, 2 * _DQ, Fraction(4), _DE),
    ((3, 8), 84, _DQ, _DQ, Fraction(1), _E),
]


@pytest.mark.parametrize(("metre", "tempo", "felt", "span", "beat", "release"), _ROWS)
def check_the_resolved_table_row(metre: tuple[int, int], tempo: int, felt: Fraction, span: Fraction, beat: Fraction,
                                 release: Fraction) -> None:
    bar = bar_length(metre=metre)
    assert felt_beat_length(metre) == felt
    landing, arrival, got = landing_of(tier=BREATH_TIER_PLAIN, window_start=Fraction(0), barline=bar, felt=felt,
                                       bar_length=bar, tempo_bpm=tempo)
    assert (got, arrival, landing / Fraction(1, metre[1]) + 1) == (span, None, beat)
    assert release_of(span=got, tempo_bpm=tempo) == release


@pytest.mark.parametrize(("metre", "tempo", "beat"), [((3, 4), 59, Fraction(2)), ((9, 8), 84, Fraction(4))])
def check_the_thinning_comma_arrives_on_the_downbeat(metre: tuple[int, int], tempo: int, beat: Fraction) -> None:
    bar, felt = bar_length(metre=metre), felt_beat_length(metre)
    landing, arrival, _span = landing_of(tier=BREATH_TIER_THINNING, window_start=Fraction(0), barline=bar, felt=felt,
                                         bar_length=bar, tempo_bpm=tempo)
    assert (arrival, landing / Fraction(1, metre[1]) + 1) == (Fraction(0), beat)


def check_the_full_comma_lands_at_its_windows_start() -> None:
    """4/4 at 59, W the bar's second half: the landing on beat 3, the span W (2.03 s)."""
    assert landing_of(tier=BREATH_TIER_COMMA, window_start=_M, barline=Fraction(1), felt=_Q, bar_length=Fraction(1),
                      tempo_bpm=59) == (_M, None, _M)


def check_a_landing_on_the_third_beat_of_a_triple_bar_is_refused() -> None:
    with pytest.raises(AssertionError, match="later than the bar's half"):
        assert_span(span=_Q, felt=_Q, bar_length=Fraction(3, 4), room=Fraction(3, 4), tempo_bpm=93)


def check_a_landing_on_the_fourth_beat_of_a_4_4_bar_is_refused() -> None:
    with pytest.raises(AssertionError, match="later than the bar's half"):
        assert_span(span=_Q, felt=_Q, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=93)


def check_a_span_over_2_58_seconds_is_refused() -> None:
    """Three crotchets at 59 last 3.05 s."""
    with pytest.raises(AssertionError, match="over twice the exemplar"):
        assert_span(span=3 * _Q, felt=_Q, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=59)


def check_no_span_under_the_cap_is_none_never_a_span_over_it() -> None:
    """A minim felt beat at 40 lasts 3 s: no whole felt beat fits under the cap -- no span (the phrase end is then
    unsuitable), never the simulation's one felt beat over the cap; at 64 the same minim fits."""
    assert span_of(felt=_M, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=40) is None
    assert landing_of(tier=BREATH_TIER_PLAIN, window_start=Fraction(0), barline=Fraction(1), felt=_M,
                      bar_length=Fraction(1), tempo_bpm=40) is None
    assert span_of(felt=_M, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=64) == _M


def check_a_cap_binding_below_the_bars_half_has_no_span_never_a_later_landing() -> None:
    """4/4 at 40: a crotchet lasts 1.5 s, so the bar's second half (two crotchets, 3 s) is over the 2.58 s cap while one
    crotchet fits under it. No span -- the phrase end is then unsuitable -- never the one crotchet, which would land on
    the fourth beat, and `assert_span` refuses that crotchet; at 59 the half bar fits (2.03 s)."""
    assert span_of(felt=_Q, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=40) is None
    assert landing_of(tier=BREATH_TIER_PLAIN, window_start=Fraction(0), barline=Fraction(1), felt=_Q,
                      bar_length=Fraction(1), tempo_bpm=40) is None
    with pytest.raises(AssertionError, match="later than the bar's half"):
        assert_span(span=_Q, felt=_Q, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=40)
    assert span_of(felt=_Q, bar_length=Fraction(1), room=Fraction(1), tempo_bpm=59) == _M


def check_a_landing_that_crosses_a_chord_change_is_refused() -> None:
    """A two-crotchet span in a one-crotchet last window would land in the window before it."""
    with pytest.raises(AssertionError, match="cross the window's chord change"):
        assert_span(span=2 * _Q, felt=_Q, bar_length=Fraction(1), room=_Q, tempo_bpm=93)


def check_a_release_under_a_quarter_second_is_refused() -> None:
    """A semiquaver at 93 lasts 0.16 s."""
    with pytest.raises(AssertionError, match="to be heard"):
        assert_release(release=_S, span=_M, tempo_bpm=93)


def check_a_release_that_is_no_legal_value_is_refused() -> None:
    with pytest.raises(AssertionError, match="no legal value"):
        assert_release(release=Fraction(3, 32), span=_M, tempo_bpm=40)


def check_a_span_too_short_for_a_heard_release_has_none() -> None:
    """A quaver span at 93 holds no legal release of a quarter second in its half (a semiquaver lasts 0.16 s): no
    release, never one under the floor; a crotchet span at 59 holds a semiquaver of 0.25 s."""
    assert release_of(span=_E, tempo_bpm=93) is None
    assert release_of(span=_Q, tempo_bpm=59) == _S
