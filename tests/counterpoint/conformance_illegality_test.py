# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Illegality: every unclean pair is refused (design S6).

Each fixture pins a realised pair that violates exactly one subject-hard law and asserts
the model is infeasible -- the solver's feasible set excludes it.
"""

from fractions import Fraction

from tests.counterpoint.support import (
    build, cells_from_notes, feasible, make_frame, pin_realised,
)

_Q: list = [Fraction(1, 4)]


def _pin(gm, subj_midis, cs_midis, dur=None) -> None:
    dur = dur or [Fraction(1, 4)] * len(subj_midis)
    pin_realised(gm, 0, cells_from_notes(dur, subj_midis, gm.geom.unit, gm.n_cells))
    pin_realised(gm, 1, cells_from_notes(dur, cs_midis, gm.geom.unit, gm.n_cells))


def check_parallel_fifths_are_refused() -> None:
    frame = make_frame(metre=(2, 4), n_bars=1, ranges={0: (60, 84), 1: (55, 79)})
    gm = build(frame)
    _pin(gm, [72, 74], [65, 67])          # C5-D5 over F4-G4: two rising perfect fifths
    assert not feasible(gm)


def check_untreated_strong_beat_dissonance_is_refused() -> None:
    frame = make_frame(metre=(2, 4), n_bars=1, ranges={0: (60, 84), 1: (55, 79)})
    gm = build(frame)
    _pin(gm, [74, 76], [72, 74])          # M2 on beat 1, both voices rise -> untreated
    assert not feasible(gm)


def check_persistent_crossing_is_refused() -> None:
    frame = make_frame(metre=(4, 4), n_bars=1, ranges={0: (55, 84), 1: (55, 79)})
    gm = build(frame)
    # subject below the CS for the whole bar (sixths, otherwise clean) -> persistent cross
    _pin(gm, [60, 62, 64, 65], [69, 71, 72, 74])
    assert not feasible(gm)


def check_out_of_range_note_is_refused() -> None:
    frame = make_frame(metre=(2, 4), n_bars=1, ranges={0: (60, 84), 1: (55, 79)})
    gm = build(frame)
    _pin(gm, [90, 72], [67, 69])          # 90 is above the subject compass ceiling
    assert not feasible(gm)


def check_over_ceiling_leap_is_refused() -> None:
    frame = make_frame(metre=(2, 4), n_bars=1, ranges={0: (60, 84), 1: (55, 79)},
                       max_leap={0: 12, 1: 12})
    gm = build(frame)
    _pin(gm, [60, 77], [64, 65])          # C4 -> F5 is 17 semitones, over the 12 ceiling
    assert not feasible(gm)
