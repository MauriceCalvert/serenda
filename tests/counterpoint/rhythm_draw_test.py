# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws for the countersubject fills (design S11.11): durations come from
the measured note-value mix named at the call, the budget fills exactly, the draw is
deterministic in its rng, and the bass mix is the slower line. The fills that pin these draws
are tested beside them (solve_complex_test, solve_layered_test)."""

import random
from fractions import Fraction

from counterpoint.duration_window import (
    CORPUS_NOTE_VALUE_SHARE, CS_NOTE_VALUE_SHARE, DurationWindow, default_window,
)
from counterpoint.rhythm_draw import draw_durations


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
