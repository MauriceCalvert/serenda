"""Falsifiable tests for the held support's REGISTER CLEARANCE (#0244 collateral, #0264).

The slow line only had to be on its own side of the figure's bar-extreme -- one semitone was
enough for L004. So a bar whose best imperfect consonance lay just past the churn put the
piece's only tune a tone away from thirty-two re-articulations a bar, where a plucked
keyboard's decay leaves nothing audible.

The gap is a MINOR SIXTH and the number is the blind ear's, not a tuning: gaps of 1, 2 and 5
semitones were rejected in an A/B and 8 accepted. An octave was tried first and refused on the
same evidence -- it lifts lines that were already clear and breaks their descent.

It applied in ONE direction until #0264, which measured the direction scoping and reversed it:
see ``check_a_soprano_led_support_clears_too``. The predicate itself now lives in
``spun_vertical`` as the single authority all four spun textures consult (L017).
"""
from common.constants import FIGURATION_SUPPORT_CLEARANCE
from register.skeleton import key_pos_midi
from realizer.spun_support import _ranked_support_positions
from realizer.spun_vertical import clears_the_figure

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


def check_the_support_states_the_missed_dim_fifth_over_the_root():
    """#0329 sub-case 3: over a diminished chord whose two moving voices sound only root + third,
    the held support states the dim-FIFTH (the quality-naming tone) rather than doubling the root,
    so the chord is heard as diminished. A vii-dim seated at B (B D F): the dim fifth is F.

    Falsifiable: with `want` empty (a triad, or the figure already sounding the fifth) the support
    prefers the ROOT, exactly as before -- the quality-tone term is inert until the tone is missed."""
    from realizer.spun_vertical import _consonance_rank
    # B-dim seated at diatonic 34 (B4 = MIDI 71): root B, third D, dim-fifth F5 at pos 38 (MIDI 77).
    # Figure at D6 = 86: F is a minor sixth and B a minor third above it (both consonant), while the
    # third D is a perfect octave (dissonant), so the real choice is root B vs the dim-fifth F.
    assert _POS_MIDI(38) == 77 and 77 % 12 == 5, "pos 38 must be the dim-fifth F"
    assert _consonance_rank(86 - 77) == 0 and _consonance_rank(86 - 71) == 0, (
        "the fixture must make F and B equally consonant, or it tests consonance not the want term")
    assert clears_the_figure(midi=77, clear_midi=86, fig_is_upper=True), "F must clear the figure"
    assert clears_the_figure(midi=71, clear_midi=86, fig_is_upper=True), "B must clear the figure"

    def ranked(want):
        return _ranked_support_positions(
            fig_midi=86, clear_midi=86, base_pos=34, fig_is_upper=True, prev_pos=None,
            inst_low=_RH_LOW, inst_high=_RH_HIGH, pos_midi=_POS_MIDI, want=want)
    assert _POS_MIDI(ranked(frozenset({5}))[0]) % 12 == 5, (
        f"with the dim-fifth still unstated the support must reach for it (pc 5, F, any octave); "
        f"got {[_POS_MIDI(p) % 12 for p in ranked(frozenset({5}))[:4]]}")
    assert (ranked(frozenset())[0] - 34) % 7 == 0, (
        "inert without a want: the support prefers the root, byte-identical to before")


def check_the_clearance_boundary_is_the_minor_sixth():
    """A perfect fifth of air is not clear; a minor sixth is. Falsifiable at both ends -- a
    threshold anywhere else moves one of these two."""
    assert FIGURATION_SUPPORT_CLEARANCE == 8, "the ear's boundary is the minor sixth"
    assert not clears_the_figure(midi=60 + 7, clear_midi=60, fig_is_upper=False)
    assert clears_the_figure(midi=60 + 8, clear_midi=60, fig_is_upper=False)


def check_a_bass_led_support_takes_the_clear_third_over_the_hugging_one():
    """THE REJECT FIXTURE. Two imperfect consonances are available over a figure topping at
    C4: E4 (MIDI 64, a major third above the extreme) and E5 (76, a sixteenth). E4 is the
    nearer to the support's own register seat and won on that -- a held note a major third
    over the churn. It now ranks below E5. Falsifiable: without the clearance term the ranking
    puts 64 first, because the seat-band preference is all that separates them."""
    top: int = _POS_MIDI(_ranked(fig_is_upper=False)[0])
    assert top - _EXTREME >= FIGURATION_SUPPORT_CLEARANCE, (
        f"the support opened on MIDI {top}, only {top - _EXTREME} semitones over the "
        f"figure's bar extreme {_EXTREME}")
    assert top == 76, f"expected E5 over the churn, got {top}"


def check_a_soprano_led_support_clears_too():
    """REVERSED by #0264, on measurement. This check asserted the opposite -- that the clearance
    is bass-led ONLY, because "a running figure high over a slow bass is already a wide,
    idiomatic spacing" and a symmetric gap "would deepen every soprano-led bass": here, demoting
    A3 under a figure topping at C4 and returning A2 a fifteenth down, "deepening the bass for
    nothing".

    The premise was reasoned from THIS synthetic bar and never measured on a piece. Measured on
    three (``prelude_fortspinnung`` G/1000 and Dm/1000, ``wtc_prelude`` C/1000, 30 bars, every
    soprano-led spun bar), bass-led-only against symmetric: the support's lowest note is
    IDENTICAL in all three (38, 38, 35) and its mean moves 0.2 / 0.3 / 1.0 semitones. Nothing
    is deepened. What moves is the top of the left hand (wtc_prelude 57 -> 52), and the tightest
    sustained vertical pair goes 2 -> 9, 7 -> 10, 2 -> 8. The two semitones the blind ear
    rejected in G/1000 bar 15 were this scoping's doing.

    The synthetic drop is real, and kept here as the honest worst case: in THIS bar symmetry
    does cost a fifteenth, because the constructed compass leaves nothing between. It does not
    happen in a piece. Falsifiable both ways -- restoring the bass-led scoping returns 57 and
    reopens G bar 15."""
    ranked: list[int] = _ranked_support_positions(
        fig_midi=_FIG, clear_midi=_EXTREME, base_pos=26, fig_is_upper=True,
        prev_pos=None, inst_low=29, inst_high=65, pos_midi=_POS_MIDI,
    )
    top: int = _POS_MIDI(ranked[0])
    assert _EXTREME - top >= FIGURATION_SUPPORT_CLEARANCE, (
        f"the soprano-led support opened on MIDI {top}, only {_EXTREME - top} semitones under "
        f"the figure's bar extreme {_EXTREME}")


def check_the_clearance_is_a_preference_and_never_a_filter():
    """Every candidate the compass and the no-crossing rule admit is still RETURNED, merely
    re-ordered -- so a bar where nothing clears still sounds instead of asserting, and the
    D013 parallel veto downstream keeps its whole list to fall back through. Falsifiable: a
    filter drops the hugging candidates entirely and this finds none."""
    ranked: list[int] = _ranked(fig_is_upper=False)
    hugging: list[int] = [p for p in ranked
                          if _POS_MIDI(p) - _EXTREME < FIGURATION_SUPPORT_CLEARANCE]
    assert hugging, "the near candidates must still be available, just ranked lower"
    assert ranked[0] not in hugging, "but none of them may be the first choice"
