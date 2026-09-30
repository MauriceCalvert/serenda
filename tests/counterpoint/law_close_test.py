"""THE CLOSE's chord law (counterpoint.law_close, operator rulings 2026-09-30).

The close sounds the home chord or IV -- or, for a subject ending on a note in neither, the primary chord holding
it: three voices complete, two voices on two different notes of it. Each clause ships the close it must refuse, and
the CP-SAT law refuses on a pinned grid exactly what the predicate refuses, and only because of the law.
"""
from fractions import Fraction

import pytest

from counterpoint.duration_window import default_window
from counterpoint.frame import SolveFrame
from counterpoint.law_close import add_final_chord, closes, closing_chords, closing_triads
from counterpoint.model_grid import GridModel, build_grid
from tests.counterpoint.support import cells_from_notes, feasible, pin_realised, tonic_slot

_C, _D, _E, _F, _G, _GS, _A, _B = 0, 2, 4, 5, 7, 8, 9, 11
_I, _IV, _V = frozenset({_C, _E, _G}), frozenset({_F, _A, _C}), frozenset({_G, _B, _D})
_AM_I, _AM_IV, _AM_V = frozenset({_A, _C, _E}), frozenset({_D, _F, _A}), frozenset({_E, _GS, _B})


def check_there_are_twenty_four_closing_triads() -> None:
    triads = closing_triads()
    assert len(triads) == 24 and all(len(t) == 3 for t in triads)
    assert _I in triads and _AM_I in triads and frozenset({_C, _E, _GS}) not in triads


def check_the_home_chord_or_iv_closes_a_subject_ending_on_either() -> None:
    for pc in (_C, _E, _G, _F, _A):
        assert closing_chords(key="C", home=_I, subject_pc=pc) == frozenset({_I, _IV}), pc
    assert closing_chords(key="Am", home=_AM_I, subject_pc=_D) == frozenset({_AM_I, _AM_IV})


def check_a_subject_ending_on_the_2nd_or_the_leading_tone_closes_on_v() -> None:
    assert closing_chords(key="C", home=_I, subject_pc=_B) == frozenset({_V})
    assert closing_chords(key="C", home=_I, subject_pc=_D) == frozenset({_V})
    assert closing_chords(key="Am", home=_AM_I, subject_pc=_GS) == frozenset({_AM_V})


def check_over_a_final_v_a_subject_ending_on_the_3rd_closes_on_i() -> None:
    assert closing_chords(key="C", home=_V, subject_pc=_E) == frozenset({_I})


def check_a_note_outside_the_scale_has_no_close() -> None:
    with pytest.raises(AssertionError, match="none of the primary chords"):
        closing_chords(key="C", home=_I, subject_pc=1)
    with pytest.raises(AssertionError, match="not a major or minor triad"):
        closing_chords(key="C", home=frozenset({_B, _D, _F}), subject_pc=_B)


def check_two_different_notes_of_an_allowed_chord_close() -> None:
    home_or_iv = frozenset({_I, _IV})
    for pair in ((_E, _C), (_C, _G), (_A, _C), (_F, _C)):
        assert closes(pair, home_or_iv), pair


def check_a_unison_a_second_and_a_foreign_chord_do_not_close() -> None:
    """The octave cannot be completed by a third voice, a second is no chord's, and E over B is iii's -- refused
    where the home chord or IV is the rule."""
    home_or_iv = frozenset({_I, _IV})
    for pair in ((_C, _C), (_C, _D), (_E, _B), (_B, _F)):
        assert not closes(pair, home_or_iv), pair


def check_a_complete_allowed_chord_closes_in_any_order() -> None:
    home_or_iv = frozenset({_I, _IV})
    for triple in ((_E, _C, _G), (_C, _A, _F), (_G, _E, _C)):
        assert closes(triple, home_or_iv), triple


def check_the_heard_failures_and_iii_do_not_close() -> None:
    """The three together-endings the operator did not hear as finished (an augmented triad, a minor ninth under a
    third, a bare doubled third), and iii, which Bob heard as a shrug."""
    home_or_iv = frozenset({_I, _IV})
    for triple in ((_E, _C, _GS), (_C, _A, _GS), (_E, _C, _C), (_E, _G, _B)):
        assert not closes(triple, home_or_iv), triple


def check_the_close_is_stated_for_two_or_three_voices_only() -> None:
    with pytest.raises(AssertionError, match="two or three voices"):
        closes((_C,), frozenset({_I}))
    with pytest.raises(AssertionError, match="pitch classes run 0-11"):
        closes((_C, 12), frozenset({_I}))


def _pinned(voices: dict[int, list[int]], *, law: bool = True) -> GridModel:
    """A 2/4 C-major grid (its final chord I) whose voices are pinned to two crotchets each, the second the close,
    under the law unless *law* is False -- the falsifier that a refusal is this law's and not the grid's. Voice 0
    is the subject."""
    frame = SolveFrame(metre=(2, 4), window=default_window(),
                       slots=(tonic_slot("C", 0, Fraction(0), Fraction(1, 2)),),
                       voice_ranges={v: (40, 84) for v in voices}, n_bars=1, n_voices=len(voices))
    gm: GridModel = build_grid(frame=frame)
    for v, midis in voices.items():
        pin_realised(gm, v, cells_from_notes([Fraction(1, 4)] * 2, midis, gm.geom.unit, gm.n_cells))
    if law:
        add_final_chord(gm)
    return gm


def _refused(voices: dict[int, list[int]]) -> bool:
    return not feasible(_pinned(voices)) and feasible(_pinned(voices, law=False))


def check_the_law_admits_a_home_third_and_refuses_an_octave() -> None:
    assert feasible(_pinned({0: [72, 76], 1: [64, 60]})), "E5 over C4 closes on I, refused"
    assert _refused({0: [74, 72], 1: [67, 60]}), "C5 over C4 closed on an octave"


def check_the_law_admits_a_complete_home_chord_and_refuses_an_incomplete_one() -> None:
    assert feasible(_pinned({0: [72, 76], 1: [69, 67], 2: [55, 48]})), "E5 G4 C3 is a complete I, refused"
    assert _refused({0: [72, 76], 1: [69, 72], 2: [55, 48]}), "E5 C5 C3 has no fifth, admitted"


def check_the_law_refuses_iii_and_admits_iv() -> None:
    assert _refused({0: [74, 76], 1: [69, 67], 2: [57, 59]}), "E5 G4 B3 is iii, admitted"
    assert feasible(_pinned({0: [74, 72], 1: [67, 69], 2: [50, 53]})), "C5 A4 F3 is IV, refused"


def check_the_law_admits_v_only_for_a_subject_on_the_leading_tone() -> None:
    assert feasible(_pinned({0: [72, 71], 1: [69, 67], 2: [52, 50]})), "B4 G4 D3 under a leading-tone subject, refused"
    assert _refused({0: [76, 79], 1: [72, 74], 2: [60, 59]}), "G5 D5 B3 is V under a subject that could close at home"
