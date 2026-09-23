"""Falsifiable tests for the spun_leapbass second voice and the per-beat helper it strikes on.

The bar is the one `spun_second_voice_contract_test` drives: C major, common time, a 16th figure
high (bar extreme E6 = 88), the second voice seated a fourth under it. Every check names a state
the leaping bass must NOT produce -- a held note, a stepping bass, a strike off the beat -- so a
regression to the held support's behaviour fails here.
"""
from fractions import Fraction

import pytest

from common.domain import RootPin
from realizer.spun_leapbass import _STRIKE_SHARE, _leaping_bass
from realizer.spun_request import SecondVoiceRequest
from register.skeleton import key_pos_midi
from theory.metre_beats import beat_onsets_in_range

_S: Fraction = Fraction(1, 16)
_LOW: int = 29
_HIGH: int = 89
_FIG: list[tuple[Fraction, Fraction, int, int]] = [
    (0 * _S, _S, 88, 3), (2 * _S, _S, 91, 5), (4 * _S, _S, 93, 6),
    (8 * _S, _S, 91, 5), (12 * _S, _S, 89, 4)]
# The seat sits UNDER the figure (position 38 = F4, MIDI 77, eleven semitones below the figure's
# lowest note); the contract test's 45 is MIDI 89, ABOVE the figure, which no strike may reach.
_BASE_POS: int = 38
# The bar's chord is seated at _BASE_POS (an F in the C-major frame: 38 % 7 = 3 -> degree 4), so its
# chord tones are the seat's root, third and fifth AS DEGREES OF THE FRAME -- F, A, C = 4, 6, 1.
_ROOT_DEGREE: int = (_BASE_POS % 7) + 1
_CHORD_DEGREES: frozenset[int] = frozenset(((_BASE_POS + o) % 7) + 1 for o in (0, 2, 4))


def _request(*, prev_pos: int | None, metre: tuple[int, int] = (4, 4)) -> SecondVoiceRequest:
    bar_end = Fraction(metre[0], metre[1])
    return SecondVoiceRequest(
        fig_notes=list(_FIG), base_pos=_BASE_POS, fig_is_upper=True,
        bar_start=Fraction(0), bar_end=bar_end, bar_span=(Fraction(0), bar_end), window_index=0, metre=metre,
        inst_low=_LOW, inst_high=_HIGH, prev_pos=prev_pos, pos_midi=key_pos_midi("C"),
        raised_pcs=frozenset(), quality_pcs=frozenset(), chord_pcs=frozenset(),
        # The pin the planner stamps for a leaping bass at a window start (#0381): the bass voice
        # owes this chord's root at the window's first beat.
        root_pin=RootPin(voice=1, onset=Fraction(0), root_pc=key_pos_midi("C")(_BASE_POS) % 12),
        prev_fig=(), prev_sup=())


def check_beat_onsets_strike_every_beat_simple_and_compound():
    q = Fraction(1, 4)
    assert beat_onsets_in_range(start=Fraction(0), end=Fraction(1), metre=(4, 4)) == [0, q, 2 * q, 3 * q]
    assert beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 4), metre=(3, 4)) == [0, q, 2 * q]
    assert beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 4), metre=(6, 8)) == [0, Fraction(3, 8)]
    assert beat_onsets_in_range(start=Fraction(0), end=Fraction(3, 8), metre=(3, 8)) == [0, Fraction(1, 8), Fraction(1, 4)]
    # A later bar's beats are absolute onsets, not bar-relative.
    assert beat_onsets_in_range(start=Fraction(2), end=Fraction(3), metre=(4, 4))[0] == 2


def check_beat_onsets_reject_an_empty_range():
    with pytest.raises(AssertionError):
        beat_onsets_in_range(start=Fraction(1), end=Fraction(1), metre=(4, 4))


def check_leaping_bass_strikes_every_beat_and_holds_nothing():
    notes, last = _leaping_bass(_request(prev_pos=None))
    assert [o for o, _d, _m, _g in notes] == [Fraction(k, 4) for k in range(4)], "one strike per beat"
    assert all(d == Fraction(1, 4) * _STRIKE_SHARE for _o, d, _m, _g in notes), "a strike, not a held beat"
    assert all(g in _CHORD_DEGREES for _o, _d, _m, g in notes), "every strike is a chord tone"
    assert isinstance(last, int) and (last % 7) + 1 == notes[-1][3]


def check_leaping_bass_opens_on_the_root_and_moves_by_leap():
    notes, _last = _leaping_bass(_request(prev_pos=None))
    assert notes[0][3] == _ROOT_DEGREE, "the bar's first strike owes the chord's root (the RootPin)"
    midis = [m for _o, _d, m, _g in notes]
    assert all(3 <= abs(b - a) <= 12 for a, b in zip(midis, midis[1:])), (
        f"a step, a repeat or a leap beyond the octave in {midis}")


def check_leaping_bass_never_strikes_under_its_seat():
    seat_midi = key_pos_midi("C")(_BASE_POS)
    notes, _last = _leaping_bass(_request(prev_pos=None))
    assert all(m >= seat_midi for _o, _d, m, _g in notes), "the seat is the floor (850's low root)"


def check_leaping_bass_stays_under_the_figure_and_in_compass():
    notes, _last = _leaping_bass(_request(prev_pos=None))
    assert all(_LOW <= m < 88 for _o, _d, m, _g in notes)


def check_leaping_bass_leaps_from_the_threaded_position():
    first, last = _leaping_bass(_request(prev_pos=None))
    second, _ = _leaping_bass(_request(prev_pos=last))
    assert abs(second[0][2] - first[-1][2]) >= 3, "the seam strike leaps from the previous bar's close"


def check_leaping_bass_in_three_four_strikes_three_times():
    notes, _last = _leaping_bass(_request(prev_pos=None, metre=(3, 4)))
    assert len(notes) == 3
