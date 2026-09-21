"""The leader's continuation under a delayed entry (#0500).

The operator's 2026-09-21 ruling: *"the first voice carries on its companion line while the
second finishes its statement past the barline."* These pin the three things that ruling
implies and that nothing else in the suite states -- WHICH slice of cs1 the leader plays, that
the slice covers the overhang exactly, and that a delayed entry's follower now sounds its whole
subject instead of being cut at the claimed bar.
"""
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_pair
from counterpoint.stretto_tail import cs1_tail, entry_overhang

_Q = Fraction(1, 4)


def _pair():
    """A four-crotchet subject with a coextensive cs1, which is what the law requires."""
    return a_pair(
        subject_degrees=[1, 2, 3, 4], subject_pitch_levels=[0, 1, 2, 3],
        subject_durations=[_Q, _Q, _Q, _Q],
        cs1_degrees=[5, 6, 7, 8], cs1_pitch_levels=[4, 5, 6, 7],
        cs1_durations=[_Q, _Q, _Q, _Q],
    )


def check_the_tail_is_cs1s_last_delay_of_time() -> None:
    """The slice is cs1's TAIL, not its head: the follower is sounding the subject's last
    `delay` there, and cs1's tail is the line certified against the subject's tail."""
    degrees, durations, levels = cs1_tail(pair=_pair(), delay=Fraction(1, 2))
    assert degrees == [7, 8], f"expected cs1's last two degrees, got {degrees}"
    assert levels == [6, 7], f"expected cs1's last two pitch levels, got {levels}"
    assert sum(durations, Fraction(0)) == Fraction(1, 2)


def check_a_straddling_note_is_truncated_at_its_head() -> None:
    """A delay that does not fall on a cs1 note boundary still covers the overhang EXACTLY --
    the note crossing the cut enters short. A gap here would print as a rest and an overlap
    would trip `output.rest_fill`'s same-voice cover assertion."""
    degrees, durations, _levels = cs1_tail(pair=_pair(), delay=Fraction(3, 8))
    assert sum(durations, Fraction(0)) == Fraction(3, 8)
    assert durations[0] == Fraction(1, 8), (
        f"the note straddling the cut kept its whole length: {durations[0]}"
    )
    assert degrees == [7, 8]


def check_a_delay_of_the_whole_subject_is_refused() -> None:
    """MUST REJECT: a follower that opens at or after its leader has finished is not a stretto,
    and there would be no certified vertical for the continuation to sound."""
    with pytest.raises(AssertionError):
        cs1_tail(pair=_pair(), delay=Fraction(1))


def check_a_cs1_shorter_than_its_subject_is_refused() -> None:
    """MUST REJECT: the slice is taken by SUBJECT offset, so a cs1 that does not run the
    subject's length cannot be indexed by one -- fail loudly rather than seat a wrong note."""
    short = a_pair(
        subject_degrees=[1, 2, 3, 4], subject_pitch_levels=[0, 1, 2, 3],
        subject_durations=[_Q, _Q, _Q, _Q],
        cs1_degrees=[5, 6], cs1_pitch_levels=[4, 5], cs1_durations=[_Q, _Q],
    )
    with pytest.raises(AssertionError):
        cs1_tail(pair=short, delay=Fraction(1, 2))


def check_an_undelayed_entry_overhangs_nothing() -> None:
    """The whole change is inert off the delayed path -- this is what keeps every other
    treatment of every genre byte-identical."""
    assert entry_overhang(
        pair=_pair(), delay=None, entry_bars=1, bar_length=Fraction(1),
    ) == Fraction(0)


def check_the_overhang_is_the_time_the_claim_does_not_cover() -> None:
    """One bar granted, a subject filling it and a half-bar delay: the entry sounds half a bar
    past its claim, and that half bar is what the next span carries as its start_offset."""
    assert entry_overhang(
        pair=_pair(), delay=Fraction(1, 2), entry_bars=1, bar_length=Fraction(1),
    ) == Fraction(1, 2)


def check_a_whole_bar_delay_is_not_refused() -> None:
    """A canonic delay of a whole bar is legitimate -- the octave canon imitates at exactly
    that. An early draft asserted overhangs below one bar and broke the octave-canon planner
    test; this pins the lesson so it is not re-introduced."""
    assert entry_overhang(
        pair=_pair(), delay=Fraction(1), entry_bars=1, bar_length=Fraction(1),
    ) == Fraction(1)
