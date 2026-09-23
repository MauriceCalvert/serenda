"""Falsifiable checks for the held strong-beat dissonance census (W7).

The census exists to ask Bach the two questions the checker's suspension branch never asks --
is a held dissonance still sounding at the NEXT strong beat, and what does a suspension's
falling step land on -- so the case it must CATCH is the one blind Bob refused
(`prize_C_11_00`, bar 2): a fourth held through both strong beats of a 4/4 bar and "resolved"
at beat 4 onto another fourth. A textbook 4-3 suspension, resolved on the off-beat onto a
third, must read as neither spanning nor late nor dissonant, or the census would manufacture
the evidence it is meant to weigh.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.harmony.held_dissonance import CONSONANT, DISSONANT, OPEN, census

_Q: Fraction = Fraction(1, 4)
# 4/4 strong beats of two bars: 1 and 3 of each.
_STRONG: tuple[Fraction, ...] = (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2))


def check_bobs_held_fourth_spans_both_accents_and_lands_late_on_a_fourth() -> None:
    """MUST-CATCH: E5 over B2, both attacked before beat 1, held through beat 3; the bass steps
    B2 -> A2 at beat 4 as the upper voice steps to D5 -- another fourth."""
    upper = [(-_Q / 4, Fraction(13, 16), 76), (Fraction(3, 4), _Q, 74),
             (Fraction(1), _Q, 72)]
    lower = [(-_Q, Fraction(1), 47), (Fraction(3, 4), _Q, 45), (Fraction(1), _Q, 48)]
    row = census(upper=upper, lower=lower, strong=_STRONG)
    assert row.held == 2, row                      # beats 1 and 3, both held fourths
    assert row.spans == 1, row                     # beat 1's two notes are still beat 3's
    assert row.landing[DISSONANT] >= 1, row        # B2 -> A2 lands under D5: a fourth
    assert row.late >= 1, row                      # from beat 1, the step comes after beat 3


def check_a_textbook_four_three_is_neither_spanning_late_nor_dissonant() -> None:
    """F5 held from beat 4 over C3 into the downbeat (a fourth), falling to E5 on the off-beat
    over the same C3 -- a third, before beat 3."""
    upper = [(-_Q, Fraction(3, 8), 77), (Fraction(1, 8), Fraction(3, 8), 76)]
    lower = [(-_Q, Fraction(3, 4), 48)]
    row = census(upper=upper, lower=lower, strong=(Fraction(0), Fraction(1, 2)))
    assert (row.held, row.spans, row.suspensions, row.late) == (1, 0, 1, 0), row
    assert row.landing[CONSONANT] == 1 and row.delays == (Fraction(1, 8),), row


def check_an_attacked_dissonance_is_not_held() -> None:
    """Both voices STRIKE the fourth on the beat: an appoggiatura's question, not this one."""
    upper = [(Fraction(0), _Q, 77), (_Q, _Q, 76)]
    lower = [(Fraction(0), Fraction(1, 2), 48)]
    row = census(upper=upper, lower=lower, strong=(Fraction(0),))
    assert row.held == 0 and row.suspensions == 0, row


def check_a_step_into_the_other_voices_silence_lands_open() -> None:
    """The resolution sounds where the other voice rests: OPEN, never folded into consonant."""
    upper = [(-_Q, Fraction(3, 8), 77), (Fraction(1, 8), Fraction(1, 8), 76)]
    lower = [(-_Q, Fraction(3, 8), 48)]
    row = census(upper=upper, lower=lower, strong=(Fraction(0),))
    assert row.landing == {CONSONANT: 0, DISSONANT: 0, OPEN: 1}, row
