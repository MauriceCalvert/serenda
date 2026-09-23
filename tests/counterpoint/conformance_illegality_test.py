# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Illegality: every unclean pair is refused (design S6).

Each fixture pins a realised pair that violates exactly one subject-hard law and asserts
the model is infeasible -- the solver's feasible set excludes it.
"""

from fractions import Fraction

from counterpoint.duration_window import DurationWindow
from tests.counterpoint.support import (
    build, cells_from_notes, feasible, make_frame, pin_realised, tonic_slot,
)

_Q: list = [Fraction(1, 4)]


def _pin(gm, subj_midis, cs_midis, dur=None) -> None:
    dur = dur or [Fraction(1, 4)] * len(subj_midis)
    pin_realised(gm, 0, cells_from_notes(dur, subj_midis, gm.geom.unit, gm.n_cells))
    pin_realised(gm, 1, cells_from_notes(dur, cs_midis, gm.geom.unit, gm.n_cells))


def _minor_frame(metre: tuple[int, int]):
    """An A-minor tonic-slot frame with a bar-length slot -- the leading-tone spelling law
    is a per-line rule, so a single tonic slot exercises it (the raise is decided by melodic
    direction, not the slot). Wide ranges keep the fixtures out of the range law."""
    slots = (tonic_slot("Am", 9, Fraction(0), Fraction(metre[0], metre[1])),)
    return make_frame(key="Am", metre=metre, slots=slots, n_bars=1,
                      ranges={0: (55, 84), 1: (48, 79)})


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


# --- Stage E: minor leading-tone spelling (both directions) ---------------------
# Am: natural 7 = G (67), raised 7 = G# (68), tonic = A (69), natural 6 = F (65),
# raised 6 = F# (66). The CS moves in consonant diatonic thirds below, so only the
# subject's degree-7/6 spelling is under test.


def check_natural_seventh_rising_to_tonic_is_refused() -> None:
    """A degree 7 stepping UP to the tonic must be the raised leading tone; the natural
    subtonic spelling of that ascent is refused."""
    gm = build(_minor_frame((2, 4)))
    _pin(gm, [67, 69], [64, 65])          # G-natural -> A: an ascent, so G must be G#
    assert not feasible(gm)


def check_raised_seventh_falling_by_step_is_refused() -> None:
    """A falling leading tone is no leading tone: a degree 7 left by a descending step must
    be natural, so the raised spelling of that descent is refused."""
    gm = build(_minor_frame((2, 4)))
    _pin(gm, [68, 65], [64, 62])          # G# -> F: a descending step, so it must be G-natural
    assert not feasible(gm)


def check_natural_submediant_rising_into_raised_seventh_is_refused() -> None:
    """The melodic-minor ascent: a degree 6 stepping up into a raised leading tone must be
    raised too (else an augmented second); the natural submediant there is refused."""
    gm = build(_minor_frame((3, 4)))
    _pin(gm, [65, 68, 69], [62, 64, 65])  # F -> G# -> A: F must be F# (whole-tone ascent)
    assert not feasible(gm)


def check_cross_voice_seventh_false_relation_is_refused() -> None:
    """Within one cell no two voices sound degree 7 in different spellings. Both voices are
    individually legal here -- the subject's G# rises to the tonic (a raised leading tone), the
    CS's G-natural is a passing tone left by a descending step -- but sounding them together is
    the false relation, which no strong-beat dissonance check catches (the clash is a passing
    tone on beat 2) and which check_piece reports NOTHING on (the tonic slot warrants no raise),
    so ONLY this law refuses it."""
    gm = build(_minor_frame((4, 4)))
    #    A  G#  A  B   over   F  G  F  E   -- G#/G collide on beat 2, both approached/left by step
    _pin(gm, [69, 68, 69, 71], [65, 67, 65, 64])
    assert not feasible(gm)


# W7: a suspension resolves BEFORE the next strong beat. Bach does in all 53 of the inventions'
# and duetti's two-voice suspensions (data/mined/*/held_dissonance.yaml). The complex solve's
# countersubject window admits notes up to a whole bar (solve_complex.cs_window), which is where
# the bound bites: without it a fourth was held through both strong beats of a bar and 'resolved'
# three beats later (the committed pair prize_C_11_00, refused by blind Bob 2026-09-23).
_LONG = DurationWindow(longest=Fraction(1), ratiospan=Fraction(1, 16))


def _held_seventh(late: bool):
    """C5 struck on beat 2 over E4 (a sixth -- prepared), HELD into beat 3 where the lower voice
    strikes D4 (a seventh); C5 falls to B4 on beat 4 (timely) or only on the next downbeat
    (late). Everything else is consonant, stepwise or contrary, so only the bound decides."""
    frame = make_frame(metre=(4, 4), n_bars=2, window=_LONG, ranges={0: (60, 84), 1: (48, 72)})
    gm = build(frame)
    q, h = Fraction(1, 4), Fraction(1, 2)
    up_dur, up = (([q, Fraction(3, 4), h, h], [76, 72, 71, 76]) if late
                  else ([q, h, q, h, h], [76, 72, 71, 72, 76]))
    pin_realised(gm, 0, cells_from_notes(up_dur, up, gm.geom.unit, gm.n_cells))
    lo_dur, lo = [q, q, q, q, h, h], [60, 64, 62, 55, 64, 60]
    pin_realised(gm, 1, cells_from_notes(lo_dur, lo, gm.geom.unit, gm.n_cells))
    return gm


def check_a_suspension_resolved_before_the_next_accent_is_legal() -> None:
    assert feasible(_held_seventh(late=False)), "a 7-6 resolved on beat 4 is a suspension"


def check_a_suspension_held_to_the_next_accent_is_refused() -> None:
    """MUST-REJECT: the same seventh, its step down struck only ON the next downbeat."""
    assert not feasible(_held_seventh(late=True))
