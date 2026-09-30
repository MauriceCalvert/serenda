# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws for the countersubject fills (design S11.11): durations come from
the measured note-value mix named at the call, the budget fills exactly, the draw is
deterministic in its rng, and the bass mix is the slower line. The fills that pin these draws
are tested beside them (solve_complex_test, solve_layered_test)."""

import random
from fractions import Fraction

import pytest

from counterpoint.duration_window import (
    CORPUS_NOTE_VALUE_SHARE, CS_NOTE_VALUE_SHARE, DurationWindow, default_window,
)
from counterpoint.rhythm_draw import close_cap_cells, draw_closing_durations, draw_durations


def _cs_window() -> DurationWindow:
    """The countersubject draw window the fills build: the subject grid, reaching the bass mix's
    longest measured value."""
    longest = max(CS_NOTE_VALUE_SHARE)
    return DurationWindow(longest=longest, ratiospan=default_window().unit / longest)


def check_draw_fills_the_budget_from_the_mix() -> None:
    window = _cs_window()
    rng = random.Random(3)
    for budget in (Fraction(1, 2), Fraction(1), Fraction(2)):
        durs = draw_durations(rng=rng, budget=budget, window=window,
                              note_value_share=CS_NOTE_VALUE_SHARE)
        assert sum(durs, Fraction(0)) == budget
        assert all(d in CS_NOTE_VALUE_SHARE for d in durs), (
            f"a drawn duration is outside the measured bass mix: {durs}"
        )


def check_draw_is_deterministic_in_rng() -> None:
    window = _cs_window()
    a = draw_durations(rng=random.Random(11), budget=Fraction(2), window=window,
                       note_value_share=CS_NOTE_VALUE_SHARE)
    b = draw_durations(rng=random.Random(11), budget=Fraction(2), window=window,
                       note_value_share=CS_NOTE_VALUE_SHARE)
    assert a == b


def check_bass_mix_draws_a_slower_line_than_the_soprano_mix() -> None:
    """The countersubject's bass mix must yield fewer, longer notes than the soprano mix over
    the same budget -- if the two mixes drew the same speed, the countersubject would run at a
    subject's speed (the fast-bass defect)."""
    window = default_window()
    budget = Fraction(8)   # many notes, so the counts are stable across the same rng stream
    sop = draw_durations(rng=random.Random(7), budget=budget, window=window,
                         note_value_share=CORPUS_NOTE_VALUE_SHARE)
    bass = draw_durations(rng=random.Random(7), budget=budget, window=window,
                          note_value_share=CS_NOTE_VALUE_SHARE)
    assert all(d in CS_NOTE_VALUE_SHARE for d in bass), "a bass draw left the measured bass mix"
    assert len(bass) < len(sop), (
        f"the bass mix did not slow the line: {len(bass)} notes vs the soprano's {len(sop)}"
    )
    sixteenth = Fraction(1, 16)
    assert (sum(1 for d in bass if d == sixteenth) / len(bass)
            < sum(1 for d in sop if d == sixteenth) / len(sop)), (
        "the bass mix draws no fewer 16ths than the soprano -- it is not the slower voice"
    )


def check_bass_window_can_draw_the_minim_and_semibreve() -> None:
    """The CS draw window (built from the bass mix's longest value) must admit the minim and
    semibreve the subject window excludes -- else the bass can never hold a long note."""
    durs = draw_durations(rng=random.Random(1), budget=Fraction(8), window=_cs_window(),
                          note_value_share=CS_NOTE_VALUE_SHARE)
    assert max(durs) >= Fraction(1, 2), (
        f"the bass window drew nothing longer than a crotchet: {max(durs)}"
    )


def check_a_closing_draw_ends_on_the_subjects_last_value() -> None:
    """THE CLOSE (2026-09-30): the countersubject's last note is the subject's own last value, struck with it,
    and the fill before it still fills its share of the budget from the mix -- even for a close off the mix."""
    window = _cs_window()
    for seed in range(40):
        for close in (Fraction(1, 4), Fraction(3, 16), Fraction(1, 8)):
            durs = draw_closing_durations(rng=random.Random(seed), budget=Fraction(1), window=window,
                                          note_value_share=CS_NOTE_VALUE_SHARE, close=close)
            assert durs[-1] == close and sum(durs, Fraction(0)) == Fraction(1)
            assert all(d in CS_NOTE_VALUE_SHARE for d in durs[:-1])


def check_a_close_outside_the_budget_or_the_grid_is_refused() -> None:
    window = _cs_window()
    with pytest.raises(AssertionError, match="inside the 1 budget"):
        draw_closing_durations(rng=random.Random(1), budget=Fraction(1), window=window,
                               note_value_share=CS_NOTE_VALUE_SHARE, close=Fraction(1))
    with pytest.raises(AssertionError, match="off the countersubject window"):
        draw_closing_durations(rng=random.Random(1), budget=Fraction(1), window=window,
                               note_value_share=CS_NOTE_VALUE_SHARE, close=Fraction(3, 32))


def check_a_close_longer_than_the_window_is_drawn_and_lifts_the_cap() -> None:
    """An imported subject held past a semibreve (5/4) still closes: the value lies on the grid, and the
    countersubject's sustain cap is lifted to it, never below the window's own longest note."""
    window = _cs_window()
    durs = draw_closing_durations(rng=random.Random(2), budget=Fraction(2), window=window,
                                  note_value_share=CS_NOTE_VALUE_SHARE, close=Fraction(5, 4))
    assert durs[-1] == Fraction(5, 4) and sum(durs, Fraction(0)) == Fraction(2)
    assert close_cap_cells(window=window, close=Fraction(5, 4)) == 20
    assert close_cap_cells(window=window, close=Fraction(1, 4)) == window.max_cells
