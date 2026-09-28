"""Falsifiable tests for the canonical VoiceLayout (finding #0156).

The layout is the ONE place the register layer is computed, so these pin the two
things the finding is about: (a) the register names mean what they say -- top is
the highest SEAT, bass the lowest, inner strictly between, and `other_outer` is the
outer-PAIR complement rather than "the bass"; and (b) the layout refuses the inputs
that would let a role silently land on the wrong index. Every accessor ships a
REJECT fixture, so a checker that never fails proves nothing.
"""

import pytest

from common import voice_layout
from common.voice_layout import VoiceLayout
from common.testing.scoring_builders import a_keyboard_scoring


def check_dense_names_top_bass_and_inner() -> None:
    """A dense 3-voice layout seats 0 on top, 2 at the bass and 1 between."""
    layout: VoiceLayout = voice_layout.dense(voice_count=3)
    assert layout.present == (0, 1, 2)
    assert layout.voice_count == 3
    assert layout.top == 0
    assert layout.bass == 2
    assert layout.inner == (1,)


def check_a_duet_has_no_inner_voice() -> None:
    """The shipping voice count: top 0, bass 1, nothing between."""
    layout: VoiceLayout = voice_layout.dense(voice_count=2)
    assert (layout.top, layout.bass, layout.inner) == (0, 1, ())


def check_from_present_sorts_a_sparse_index_set() -> None:
    """A renderer holding only the keys of spec.octaves still gets register order."""
    layout: VoiceLayout = voice_layout.from_present(indices=[2, 0])
    assert layout.present == (0, 2)
    assert (layout.top, layout.bass, layout.inner) == (0, 2, ())


def check_from_scoring_agrees_with_the_keyboard_seat() -> None:
    """The layout IS the scorer's seat: the bass is the highest index (the left
    hand), not "the voice that is not the lead"."""
    layout: VoiceLayout = voice_layout.from_scoring(
        scoring=a_keyboard_scoring(voice_count=3))
    assert layout.bass == 2
    assert layout.top == 0


def check_other_outer_is_the_pair_complement_not_the_bass() -> None:
    """The non-lead outer voice of a BASS-led span is the TOP, never the bass."""
    layout: VoiceLayout = voice_layout.dense(voice_count=3)
    assert layout.other_outer(voice=layout.bass) == 0
    assert layout.other_outer(voice=layout.top) == 2


def check_other_outer_rejects_an_inner_voice() -> None:
    """REJECT: an inner voice has no outer partner -- silently returning `top +
    bass - v` there is exactly how a role lands on the wrong index."""
    layout: VoiceLayout = voice_layout.dense(voice_count=3)
    with pytest.raises(AssertionError):
        layout.other_outer(voice=1)


def check_unsorted_present_is_rejected() -> None:
    """REJECT: a descending index tuple would invert top and bass."""
    with pytest.raises(AssertionError):
        VoiceLayout(present=(2, 0, 1))


def check_duplicate_present_is_rejected() -> None:
    """REJECT: a repeated seat means two voices claim one register rank."""
    with pytest.raises(AssertionError):
        VoiceLayout(present=(0, 1, 1))


def check_empty_present_is_rejected() -> None:
    """REJECT: a layout with no voices has no top and no bass."""
    with pytest.raises(AssertionError):
        VoiceLayout(present=())


def check_preferences_are_the_scorer_dict() -> None:
    """The scorer's register preferences are single-sourced from the layout."""
    assert voice_layout.dense(voice_count=4).preferences() == {
        0: "high", 1: "mid", 2: "mid", 3: "low"}
    assert voice_layout.dense(voice_count=1).preferences() == {0: "high"}


def check_spin_frame_names_the_emit_convention() -> None:
    """LAYER 3: fortspinnung emits soprano 0, bass 1, then its inner fills -- an
    EMIT index, not a register rank."""
    frame = voice_layout.dense(voice_count=4).spin_frame()
    assert (frame.top, frame.bass, frame.fill_slots) == (0, 1, (2, 3))


def check_spin_frame_rejects_a_layout_with_no_bass_slot() -> None:
    """REJECT: a spin frame emits a soprano AND a bass, so one voice cannot hold
    both emit slots."""
    with pytest.raises(AssertionError):
        voice_layout.dense(voice_count=1).spin_frame()
