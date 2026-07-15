"""The head-descent opening intro (operator ear 2026-07-15; device_schedule_executor.md S14).

A minim REST then a descending quaver tetrachord (degrees 1-7-6-5 from the tonic octave),
unaccompanied -- the anacrusis pickup before the spin engages. Positive musical: bar 1's four
quavers are exactly C5 B4 A4 G4 in C, in the SECOND half of the bar. Negative musical: the head
must strictly DESCEND (announce the falling gesture), never rise/sit flat. Positive technical: the
intro is unaccompanied (no bass). Negative technical: a bass-led spec fails loud.
"""
from fractions import Fraction

import pytest

from common.domain import FigurationSpec
from driver import compose
from figuration.figuration_head_descent import _render_head_descent_span


def _bar1(genre="prelude_fortspinnung", seed=1000, home="C"):
    r = compose(brief_dict={"genre": genre, "seed": seed, "home_key": home},
                output_dir=None, total_bars=None, trace=False, humanise_profile=None)
    bl = r.plan.bar_length
    return [n for n in r.notes if n.onset < bl]


def check_intro_soprano_is_a_descending_quaver_tetrachord_in_the_second_half():
    top = sorted((n for n in _bar1() if n.voice == 0), key=lambda n: n.onset)
    assert len(top) == 4, f"a 4/4 head is 4 quavers, got {len(top)}"
    assert [n.pitch for n in top] == [72, 71, 69, 67], \
        f"C major head must be C5 B4 A4 G4, got {[n.pitch for n in top]}"
    assert all(n.duration == Fraction(1, 8) for n in top), "the head notes are quavers"
    # a minim rest opens the bar: the first quaver lands on the second half (beat 3).
    assert top[0].onset == Fraction(1, 2), f"the descent starts at the half-bar, got {top[0].onset}"


def check_intro_strictly_descends():
    # negative musical: the head must fall (announce the descending gesture), never rise or sit flat.
    top = sorted((n for n in _bar1() if n.voice == 0), key=lambda n: n.onset)
    assert all(b.pitch < a.pitch for a, b in zip(top, top[1:])), \
        f"the head must strictly descend, got {[n.pitch for n in top]}"


def check_intro_is_unaccompanied():
    # the anacrusis is a bare soprano pickup: no bass sounds in bar 1 (a minim rest, then quavers).
    bass = [n for n in _bar1() if n.voice == 1]
    assert bass == [], f"the intro is unaccompanied, got {len(bass)} bass note(s)"


def check_head_descent_requires_soprano_lead():
    # negative technical: the anacrusis is soprano-led -> a bass-led spec is a config error (fail
    # loud). The assert fires before the grid is touched, so a None grid/scoring is fine here.
    spec = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,),
                          figure_family="head_descent", lead_role="bass")
    with pytest.raises(AssertionError):
        _render_head_descent_span(spec, scoring=None, bar_length=Fraction(1),
                                  metre=(4, 4), harmonic_grid=None)
