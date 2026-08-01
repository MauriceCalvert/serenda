"""Falsifiable tests for the bass-led support's REGISTER CLEARANCE (#0244 collateral).

Under a bass-led figure the slow line only had to be above the figure's bar-extreme -- one
semitone was enough for L004. So a bar whose best imperfect consonance lay just over the
churn put the piece's only tune a tone above thirty-two re-articulations a bar, where a
plucked keyboard's decay leaves nothing audible. The seat already aimed an octave clear
(``figuration_spun_seat._BASS_LED_SUPPORT_LIFT``); the note is chosen here, and here it did
not ask.

The gap is a MINOR SIXTH and the number is the blind ear's, not a tuning: gaps of 1, 2 and 5
semitones were rejected in an A/B and 8 accepted. An octave was tried first and refused on the
same evidence -- it lifts lines that were already clear and breaks their descent.
"""
from figuration._skeleton import key_pos_midi
from figuration.figuration_spun_support import (
    _BASS_LED_SUPPORT_CLEARANCE,
    _clears_the_figure,
    _ranked_support_positions,
)

_POS_MIDI = key_pos_midi("C")
_RH_LOW, _RH_HIGH = 53, 89

# A C-major tonic bar: the support's root base at diatonic 28 (C4 = MIDI 60), the figure's
# bar-extreme also at 60, and the figure sounding C4 against the support.
_BASE, _EXTREME, _FIG = 28, 60, 60


def _ranked(*, fig_is_upper: bool) -> list[int]:
    return _ranked_support_positions(
        fig_midi=_FIG, clear_midi=_EXTREME, base_pos=_BASE, fig_is_upper=fig_is_upper,
        prev_pos=None, inst_low=_RH_LOW, inst_high=_RH_HIGH, pos_midi=_POS_MIDI,
    )


def check_the_clearance_boundary_is_the_minor_sixth():
    """A perfect fifth of air is not clear; a minor sixth is. Falsifiable at both ends -- a
    threshold anywhere else moves one of these two."""
    assert _BASS_LED_SUPPORT_CLEARANCE == 8, "the ear's boundary is the minor sixth"
    assert not _clears_the_figure(midi=60 + 7, clear_midi=60, fig_is_upper=False)
    assert _clears_the_figure(midi=60 + 8, clear_midi=60, fig_is_upper=False)


def check_a_bass_led_support_takes_the_clear_third_over_the_hugging_one():
    """THE REJECT FIXTURE. Two imperfect consonances are available over a figure topping at
    C4: E4 (MIDI 64, a major third above the extreme) and E5 (76, a sixteenth). E4 is the
    nearer to the support's own register seat and won on that -- a held note a major third
    over the churn. It now ranks below E5. Falsifiable: without the clearance term the ranking
    puts 64 first, because the seat-band preference is all that separates them."""
    top: int = _POS_MIDI(_ranked(fig_is_upper=False)[0])
    assert top - _EXTREME >= _BASS_LED_SUPPORT_CLEARANCE, (
        f"the support opened on MIDI {top}, only {top - _EXTREME} semitones over the "
        f"figure's bar extreme {_EXTREME}")
    assert top == 76, f"expected E5 over the churn, got {top}"


def check_a_soprano_led_support_is_untouched():
    """The clearance is bass-led ONLY, mirroring the seat lift's own asymmetry: a running
    figure high over a slow bass is already a wide, idiomatic spacing, and forcing a gap
    DOWNWARD would deepen every soprano-led bass.

    An A-minor-ish bar seated at diatonic 26 (A3), the figure's lowest note at C4: the
    support takes A3 itself, a minor third under the figure and the nearest root in band.
    Falsifiable: a symmetric clearance demotes it -- three semitones is not a sixth -- and
    returns A2 (MIDI 45) a fifteenth down, deepening the bass for nothing."""
    ranked: list[int] = _ranked_support_positions(
        fig_midi=_FIG, clear_midi=_EXTREME, base_pos=26, fig_is_upper=True,
        prev_pos=None, inst_low=29, inst_high=65, pos_midi=_POS_MIDI,
    )
    assert _POS_MIDI(ranked[0]) == 57, "the soprano-led ranking must not move"


def check_the_clearance_is_a_preference_and_never_a_filter():
    """Every candidate the compass and the no-crossing rule admit is still RETURNED, merely
    re-ordered -- so a bar where nothing clears still sounds instead of asserting, and the
    D013 parallel veto downstream keeps its whole list to fall back through. Falsifiable: a
    filter drops the hugging candidates entirely and this finds none."""
    ranked: list[int] = _ranked(fig_is_upper=False)
    hugging: list[int] = [p for p in ranked
                          if _POS_MIDI(p) - _EXTREME < _BASS_LED_SUPPORT_CLEARANCE]
    assert hugging, "the near candidates must still be available, just ranked lower"
    assert ranked[0] not in hugging, "but none of them may be the first choice"
