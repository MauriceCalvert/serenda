"""The head-descent opening intro (operator ear 2026-07-15; device_schedule_executor.md S14).

A bare descending crotchet tetrachord (degrees 1-7-6-5 from the tonic octave) over a held tonic,
announcing the piece before the spin engages. Positive musical: bar 1 is exactly C5 B4 A4 G4 in C.
Negative musical: the head must strictly DESCEND (announce the falling gesture), never rise/sit
flat. Positive technical: the bass is one held tonic. Negative technical: a bass-led spec fails
loud (the family has a held bass).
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


def check_intro_soprano_is_a_descending_crotchet_tetrachord():
    top = sorted((n for n in _bar1() if n.voice == 0), key=lambda n: n.onset)
    assert len(top) == 4, f"a 4/4 head is 4 crotchets, got {len(top)}"
    assert [n.pitch for n in top] == [72, 71, 69, 67], \
        f"C major head must be C5 B4 A4 G4, got {[n.pitch for n in top]}"
    assert all(n.duration == Fraction(1, 4) for n in top), "the head notes are crotchets"


def check_intro_strictly_descends():
    # negative musical: the head must fall (announce the descending gesture), never rise or sit flat.
    top = sorted((n for n in _bar1() if n.voice == 0), key=lambda n: n.onset)
    assert all(b.pitch < a.pitch for a, b in zip(top, top[1:])), \
        f"the head must strictly descend, got {[n.pitch for n in top]}"


def check_intro_over_a_single_held_tonic():
    bass = [n for n in _bar1() if n.voice == 1]
    assert len(bass) == 1, f"the intro bass is a single held tonic, got {len(bass)} notes"
    assert bass[0].duration == Fraction(1, 1), "the tonic is held the whole bar"
    assert bass[0].pitch % 12 == 0, f"C major intro bass is a C, got midi {bass[0].pitch}"


def check_head_descent_requires_soprano_lead():
    # negative technical: the family has a held bass -> a bass-led spec is a config error (fail
    # loud). The assert fires before the grid is touched, so a None grid/scoring is fine here.
    spec = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,),
                          figure_family="head_descent", lead_role="bass")
    with pytest.raises(AssertionError):
        _render_head_descent_span(spec, scoring=None, bar_length=Fraction(1),
                                  metre=(4, 4), harmonic_grid=None)
