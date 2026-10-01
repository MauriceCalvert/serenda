"""planner.phrase_breath_thinning: the thinning comma as the runner builds it (the BR design's S3.3, S4.2), on the
V -> I of tests/breath_runner_fixture.py with a long tonic window (bar 2: G major [1, 5/4), C major [5/4, 2); P = 1,
the arrival 5/4, the landing 3/2).

- a runner BELOW holds the dominant root into the arrival and lands on the tonic root there, held to the release;
- a runner ABOVE walks into the leading tone at the arrival, resolves it to the tonic there BY STEP (LT -> T), then
  continues toward its own landing at `t` on W's third, reached by step -- must reject a continuation sounding the
  held tonic root after the resolution, and a resolution not by step;
- a continuation holding the resolution alone cannot reach its landing by step: refused (L030).
"""
import pytest

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD, BREATH_MODE_APPROACH, BREATH_MODE_HOLD
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell
from planner.phrase_breath_approach import ApproachFrame
from planner.phrase_breath_comma import tonic_of
from planner.phrase_breath_runner import approach_frame
from planner.phrase_breath_seat import anchor
from planner.phrase_breath_thinning import thinning_comma
from tests import breath_runner_fixture as fx

_DOMINANT_PC: int = 7


def _frame(lead: int, cell: GestureCell = fx.SEMIQUAVERS) -> ApproachFrame:
    return approach_frame(breath=fx.breath(kind=fx.THINNING),
                          parts=fx.windows(kind=fx.THINNING, lead=lead, cell=cell), entries={})


def check_a_lower_runner_lands_on_the_tonic_at_the_arrival() -> None:
    frame = _frame(fx.BASS)
    b = frame.breath
    notes, mode, member = thinning_comma(frame)
    assert (mode, member) == (BREATH_MODE_HOLD, BREATH_MEMBER_ROOT)
    assert [(o, o + d) for o, d, _m, _g in notes] == [(b.approach, b.arrival), (b.arrival, b.release)]
    assert notes[0][2] % PIECE_OCTAVE_SEMITONES == _DOMINANT_PC
    assert notes[1][2] == frame.landing.frame.pos_midi(tonic_of(frame))


def check_an_upper_runner_resolves_at_the_arrival_and_settles_on_the_third() -> None:
    """LT at the arrival's eve, the tonic at the arrival a semitone up; after it no note on the held tonic root; the
    landing on W's third at t by step, held to the release."""
    frame = _frame(fx.SOPRANO)
    b = frame.breath
    notes, mode, member = thinning_comma(frame)
    assert (mode, member) == (BREATH_MODE_APPROACH, BREATH_MEMBER_THIRD)
    before = [n for n in notes if n[0] < b.arrival]
    after = [n for n in notes if b.arrival <= n[0] < b.landing]
    landing = notes[-1]
    tonic = frame.landing.frame.pos_midi(tonic_of(frame))
    assert after[0][:3] == (b.arrival, after[0][1], tonic) and tonic - before[-1][2] == 1
    assert all(m % PIECE_OCTAVE_SEMITONES != b.root_pc for _o, _d, m, _g in after[1:]), after
    third = frame.landing.frame.pos_midi(anchor(frame.landing, 0, BREATH_MEMBER_THIRD))
    assert landing[:3] == (b.landing, b.release - b.landing, third) and 1 <= abs(third - after[-1][2]) <= 2


def check_a_continuation_holding_the_resolution_alone_is_refused() -> None:
    """Must-reject: the crotchet cell's continuation over one felt beat is the tonic alone -- its landing would be a
    leap of a third from the resolution, never a step."""
    with pytest.raises(AssertionError, match="holds the resolution alone"):
        thinning_comma(_frame(fx.SOPRANO, cell=fx.CROTCHETS))
