"""The line plan's NEW predicates, FM S4.3 items 7 and 9-12 (docs/Tier3_Design/figure_memory.md), each held
to its definition with the fixtures it must REJECT (E007): an apex window of two strikes, a direct octave
whose upper voice steps, moves contrary or leaves an octave, an alternation of one pitch, a circle wider
than a major third or on two pitches, and a seventh left by a step down or a repeat.
"""
from planner.line_kernel_predicates import (
    apex,
    apex_allows,
    is_circle,
    is_direct_octave,
    is_xyxy,
    leaves_seventh,
)


def check_the_apex_is_the_first_onset_of_the_highest_note() -> None:
    assert apex([60, 67, 64]) == (1, 67)
    assert apex([67, 60, 67]) == (0, 67)


def check_two_strikes_have_no_apex() -> None:
    assert apex([60, 67]) is None
    assert apex([]) is None


def check_the_apex_keeps_its_note_and_nothing_sounds_above_it() -> None:
    assert apex_allows(peak=(1, 67), index=1, pitch=67)
    assert not apex_allows(peak=(1, 67), index=1, pitch=65)     # the apex onset must keep G's note
    assert apex_allows(peak=(1, 67), index=2, pitch=67)
    assert not apex_allows(peak=(1, 67), index=0, pitch=69)     # nothing above it, before or after


def check_a_direct_octave_leaps_the_upper_voice_into_an_octave() -> None:
    assert is_direct_octave(a1=64, b1=57, a2=72, b2=60)         # fifth -> octave, upper +8, lower +3
    assert is_direct_octave(a1=57, b1=64, a2=60, b2=72)         # the same with the voices' order swapped


def check_a_direct_octave_rejects_a_step_contrary_or_octave_departure() -> None:
    assert not is_direct_octave(a1=71, b1=55, a2=72, b2=60)     # the upper voice steps
    assert not is_direct_octave(a1=76, b1=57, a2=72, b2=60)     # contrary motion
    assert not is_direct_octave(a1=64, b1=52, a2=72, b2=60)     # from an octave: D013's, not this
    assert not is_direct_octave(a1=64, b1=60, a2=72, b2=60)     # oblique
    assert not is_direct_octave(a1=64, b1=57, a2=71, b2=60)     # arrives on no octave


def check_x_y_x_y_alternates_two_pitches() -> None:
    assert is_xyxy(p0=60, p1=62, p2=60, p3=62)
    assert not is_xyxy(p0=60, p1=60, p2=60, p3=60)
    assert not is_xyxy(p0=60, p1=62, p2=60, p3=64)


def check_the_circle_turns_on_three_pitches_within_a_major_third() -> None:
    assert is_circle(p0=60, p1=62, p2=64, p3=60)
    assert is_circle(p0=64, p1=62, p2=60, p3=64)


def check_the_circle_rejects_a_wide_turn_two_pitches_or_no_return() -> None:
    assert not is_circle(p0=60, p1=62, p2=65, p3=60)            # a fourth wide
    assert not is_circle(p0=60, p1=62, p2=60, p3=60)            # two pitches
    assert not is_circle(p0=60, p1=62, p2=64, p3=62)            # no return


def check_a_seventh_led_up_or_leapt_from_is_an_instance() -> None:
    assert leaves_seventh(p1=65, p2=67, seventh=5)
    assert leaves_seventh(p1=65, p2=60, seventh=5)


def check_a_seventh_resolving_down_or_held_is_not() -> None:
    assert not leaves_seventh(p1=65, p2=64, seventh=5)
    assert not leaves_seventh(p1=65, p2=63, seventh=5)
    assert not leaves_seventh(p1=65, p2=65, seventh=5)
    assert not leaves_seventh(p1=64, p2=67, seventh=5)          # not on the seventh
