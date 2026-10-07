"""planner.phrase_breath_comma: the full comma as the runner builds it (the BR design's S4.2, S4.3), on the half-bar
V -> I of tests/breath_runner_fixture.py (bar 2: G major [1, 3/2), C major [3/2, 2); P = 1, the landing 3/2).

- a runner BELOW its principal holds the dominant root at V's planned seat from P to the landing and lands on the
  tonic root at W's planned seat (5 -> 1), held to the release;
- a runner ABOVE walks into the leading tone (W's tonic's step below at W's planned seat): it never opens on the held
  dominant root and never sounds it, its leading tone is LAST, reached by step or from the tonic's upper step a third
  above (2 -> 7 -> 1), and it lands on the tonic by step;
- where V's planned seat lies an octave from W's the upper walk still ends on the leading tone at W's seat (BR.1b's
  one-seat refusal was dropped by his answer 6, 2026-10-07: "prefer the comma");
- `leading_tone_approach` must reject a leading tone reached by a tritone, an octave or a repeat (the previous note
  becomes the tonic's upper step), and keeps a step below, the tonic above and 2.
The hold continuing its part's own earlier strike, and its must-reject re-strike, are phrase_breath_held_test's.
"""
from dataclasses import replace
from fractions import Fraction


from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MODE_APPROACH, BREATH_MODE_HOLD
from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.phrase_breath_approach import ApproachFrame
from planner.phrase_breath_comma import full_comma, leading_tone_approach, tonic_of
from planner.phrase_breath_runner import approach_frame
from planner.phrase_breath_seat import anchor
from tests import breath_runner_fixture as fx

_Q = Fraction(1, 8)
_DOMINANT_PC: int = 7


def _frame(lead: int, family: str | None = None) -> ApproachFrame:
    return approach_frame(breath=fx.breath(kind=fx.COMMA), parts=fx.windows(kind=fx.COMMA, lead=lead, family=family),
                          entries={})


def check_a_lower_runner_holds_the_dominant_root_and_lands_on_the_tonic() -> None:
    frame = _frame(fx.BASS)
    b = frame.breath
    notes, mode, member = full_comma(frame)
    hold = frame.approach.frame.pos_midi(anchor(frame.approach, 0, BREATH_MEMBER_ROOT))
    tonic = frame.landing.frame.pos_midi(tonic_of(frame))
    assert (mode, member) == (BREATH_MODE_HOLD, BREATH_MEMBER_ROOT)
    assert [(o, d, m) for o, d, m, _g in notes] == [(b.approach, b.landing - b.approach, hold),
                                                    (b.landing, b.release - b.landing, tonic)]
    assert hold % PIECE_OCTAVE_SEMITONES == _DOMINANT_PC and tonic % PIECE_OCTAVE_SEMITONES == b.root_pc


def _upper(family: str | None = None) -> tuple[ApproachFrame, list, int, int]:
    frame = _frame(fx.SOPRANO, family)
    notes, mode, member = full_comma(frame)
    assert (mode, member) == (BREATH_MODE_APPROACH, BREATH_MEMBER_ROOT)
    tonic = frame.landing.frame.pos_midi(tonic_of(frame))
    leading = frame.landing.frame.pos_midi(tonic_of(frame) - 1)
    return frame, notes, tonic, leading


def check_an_upper_runner_walks_2_7_1_into_the_tonic() -> None:
    """The leading tone last, reached from 2 or by step, rising a semitone to the tonic at the landing, which is held
    to the release; no approach note on the held dominant root."""
    frame, notes, tonic, leading = _upper()
    b = frame.breath
    approach, landing = notes[:-1], notes[-1]
    assert landing[:3] == (b.landing, b.release - b.landing, tonic) and tonic - leading == 1
    assert approach[-1][2] == leading and approach[-1][0] + approach[-1][1] == b.landing
    assert approach[-2][2] - leading in (-1, -2, 1, 2, 3, 4)
    assert all(m % PIECE_OCTAVE_SEMITONES != _DOMINANT_PC for _o, _d, m, _g in approach), approach


def check_an_upper_runner_never_opens_on_the_held_root() -> None:
    """Must-reject: the parallel family's rule opens its figure on the root; at a comma it opens on the third."""
    frame, notes, _tonic, _leading = _upper(FIGURE_FAMILY_PARALLEL)
    assert frame.opening == BREATH_MEMBER_ROOT and notes[0][2] % PIECE_OCTAVE_SEMITONES != _DOMINANT_PC


def _walk(prev: int, lt: int) -> list:
    return [(Fraction(1), _Q, prev - 3), (Fraction(9, 8), _Q, prev), (Fraction(5, 4), _Q, lt)]


def check_the_leading_tone_is_reached_by_step_or_from_2() -> None:
    frame = _frame(fx.SOPRANO)
    tonic = tonic_of(frame)
    for prev in (tonic - 2, tonic, tonic + 1):
        walk = _walk(prev, tonic - 1)
        assert leading_tone_approach(walk, frame=frame, tonic=tonic) == walk, prev


def check_a_leading_tone_reached_by_a_tritone_an_octave_or_a_repeat_is_refused_for_2() -> None:
    """Must-reject: F -> B (a tritone), B -> B an octave below, B -> B: the previous note becomes D, the tonic's upper
    step a third above the leading tone."""
    frame = _frame(fx.SOPRANO)
    tonic = tonic_of(frame)
    for prev in (tonic - 4, tonic - 8, tonic - 1):
        got = leading_tone_approach(_walk(prev, tonic - 1), frame=frame, tonic=tonic)
        assert [p for _o, _d, p in got[-2:]] == [tonic + 1, tonic - 1], prev


def check_the_upper_walk_lands_on_w_s_leading_tone_wherever_v_is_seated() -> None:
    """Must-reject BR.1b's one-seat refusal (prelude_drawn_7 b10; dropped by his answer 6): on the fixture's agreeing
    seats the walk stays within an octave of its leading tone; V's seat moved an octave up or down is walked, never
    refused, and still ends on the leading tone at W's seat, into the tonic."""
    frame = _frame(fx.SOPRANO)
    leading = frame.landing.frame.pos_midi(tonic_of(frame) - 1)
    tonic = frame.landing.frame.pos_midi(tonic_of(frame))
    notes = full_comma(frame)[0]
    assert all(abs(m - leading) < PIECE_OCTAVE_SEMITONES for _o, _d, m, _g in notes), notes
    for octave in (-1, 1):
        moved = full_comma(replace(frame, approach_shift=frame.approach_shift + octave))[0]
        assert [m for _o, _d, m, _g in moved[-2:]] == [leading, tonic], (octave, moved)
