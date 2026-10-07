"""Tests for `cadence.final_coverage.final_drawable` -- the predicate the metre draw is filtered by.

Its contract is AGREEMENT with the draw: a request is drawable exactly when
`cadence_retrieval.draw_retrieved_final` returns a final for it, for every seed. Every positive
ships beside a request it must REJECT, read off the real committed vocabulary.
"""
from fractions import Fraction

import pytest

from cadence import cadence_retrieval as cr
from cadence.cadence_line_sources import line_counts
from cadence.final_coverage import final_drawable
from common.constants import FULL_MIDI_RANGE
from planner.cadence_final_draw import final_variant

_SIXTEENTH: Fraction = Fraction(1, 16)
# The C tonic, and a compass that cannot constrain. #0481 gave `draw_retrieved_final` a
# SEATABILITY clause -- a gesture moves by whole octaves, so a final wider than the voices'
# compass has no legal placement -- and `final_drawable` is deliberately compass-BLIND: it asks
# only whether the VOCABULARY holds a final for the request. The two therefore agree exactly when
# the compass does not bite, so these tests make it inert and keep testing what the predicate
# models. A compass-dependent disagreement is #0481's own subject, not this file's.
_TONIC_PC: int = 0


def _unconstraining(voice_count: int) -> tuple[tuple[int, int], ...]:
    """A full-MIDI compass per voice, top to bottom: every final is seatable in it."""
    return tuple(FULL_MIDI_RANGE for _ in range(voice_count))


def _draw_succeeds(*, mode: str, metre: tuple[int, int], voice_count: int, variant: int,
                   authentic_frame: bool, subdivision: Fraction = _SIXTEENTH) -> bool:
    """Whether the real draw returns a final (it throws, by L030, when none fits)."""
    try:  # lawcheck: L001 the draw's no-fallback refusal IS the observable being compared
        cr.draw_retrieved_final(one_body=None, 
            mode=mode, metre=metre, subdivision=subdivision, variant=variant,
            voice_count=voice_count, tonic_pc=_TONIC_PC,
            compasses=_unconstraining(voice_count), authentic_frame=authentic_frame)
    except AssertionError:
        return False
    return True


def check_a_common_request_is_drawable() -> None:
    """POSITIVE: a major 4/4 two-voice running piece has closes."""
    assert final_drawable(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)


def check_a_metre_with_no_final_is_not_drawable() -> None:
    """REJECT: the vocabulary holds no 5/4 final at all."""
    assert not final_drawable(mode="major", metre=(5, 4), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)


def check_a_real_minor_gap_is_not_drawable() -> None:
    """REJECT, the mode asymmetry the metre draw exists to see: Bach's 9/8 closes after a 16th body
    that the draw can stamp are major; there is no minor one at two voices."""
    assert final_drawable(mode="major", metre=(9, 8), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)
    assert not final_drawable(mode="minor", metre=(9, 8), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)


def check_voice_count_narrows_the_closes() -> None:
    """REJECT, the voice-count asymmetry: minor 2/4 closes at two voices, not at three."""
    assert final_drawable(mode="minor", metre=(2, 4), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)
    assert not final_drawable(mode="minor", metre=(2, 4), subdivision=_SIXTEENTH, voice_count=3, authentic_frame=False)


def check_the_seed_34_crash_request_is_now_drawable() -> None:
    """The Em klage prelude, seed 34: a minor 2/4 two-voice piece on a 16th surface. The median-note
    surface filter admitted no minor 2/4 final and the draw threw; the body/close currency filter
    admits Bach's broadened ones."""
    assert final_drawable(mode="minor", metre=(2, 4), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)
    assert _draw_succeeds(mode="minor", metre=(2, 4), voice_count=2, variant=final_variant(seed=34),
                          authentic_frame=False)


def check_drawable_agrees_with_the_draw_for_every_variant() -> None:
    """THE CONTRACT: over every (mode, metre) the vocabulary holds, at every line count a close
    line-source row is given for (S1.0 C15), the predicate says yes exactly when the draw returns a
    final -- for each variant tried, since the walk covers the whole pool from any start."""
    slices = {(e["mode"], tuple(e["metre"])) for e in cr._library()}
    assert line_counts() == (2, 3, 4), line_counts()
    for mode, metre in sorted(slices):
        for voice_count in line_counts():
            for authentic_frame in (False, True):
                drawable = final_drawable(mode=mode, metre=metre, subdivision=_SIXTEENTH,
                                          voice_count=voice_count, authentic_frame=authentic_frame)
                for variant in (0, 7, 1000, 4093):
                    assert _draw_succeeds(
                        mode=mode, metre=metre, voice_count=voice_count, variant=variant,
                        authentic_frame=authentic_frame) == drawable, (
                        mode, metre, voice_count, authentic_frame, variant, drawable)


def check_the_authentic_frame_refuses_a_metre_bach_left_no_v_i_frame_in() -> None:
    """REJECT, the Form's gate reaching the metre draw: at an 8th surface the ONE major 4/2 two-voice
    final (BWV 1078, whose lowest line reaches the tonic B-flat-E-F, by the leading tone) states no
    V-I in its own two lines, so a Form that asks for the authentic frame is offered no 4/2 -- and the draw agrees."""
    eighth: Fraction = Fraction(1, 8)
    assert final_drawable(mode="major", metre=(4, 2), subdivision=eighth, voice_count=2,
                          authentic_frame=False)
    assert not final_drawable(mode="major", metre=(4, 2), subdivision=eighth, voice_count=2,
                              authentic_frame=True)
    assert not _draw_succeeds(mode="major", metre=(4, 2), voice_count=2, variant=0,
                              subdivision=eighth, authentic_frame=True)


def check_a_bad_request_is_refused() -> None:
    """Defensive: an unknown mode, a one-voice close or a non-positive surface throws."""
    with pytest.raises(AssertionError):
        final_drawable(mode="dorian", metre=(4, 4), subdivision=_SIXTEENTH, voice_count=2, authentic_frame=False)
    with pytest.raises(AssertionError):
        final_drawable(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, voice_count=1, authentic_frame=False)
    with pytest.raises(AssertionError):
        final_drawable(mode="major", metre=(4, 4), subdivision=Fraction(0), voice_count=2, authentic_frame=False)
