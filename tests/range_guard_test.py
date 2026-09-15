"""Reject fixtures for the born-in-compass exit guard (operator law 2026-06-29, E007).

`common.range_guard.assert_in_range` runs on the generator exits and carries two refusals -- a note in
an unscored voice, and a note outside its voice's instrument range -- that no fixture had ever made
fire. `a_scoring` is a two-hand harpsichord: RH 53-89 in voice 0, LH 29-65 in voice 1.
"""
import pytest

from common.range_guard import assert_in_range
from common.testing.dto_builders import a_note, a_scoring

_WHERE: str = "range_guard_test span bars 3-4"


def check_notes_inside_their_compass_pass() -> None:
    """CONTROL: the guard must not refuse a note its instrument can sound."""
    notes = [a_note(pitch=72, voice=0), a_note(pitch=41, voice=1)]
    assert_in_range(notes=notes, scoring=a_scoring(), where=_WHERE)


def check_a_note_above_its_compass_is_refused() -> None:
    """REJECT: one semitone above the right hand's top."""
    with pytest.raises(AssertionError, match="OUT OF its instrument range"):
        assert_in_range(notes=[a_note(pitch=90, voice=0)], scoring=a_scoring(), where=_WHERE)


def check_a_note_below_its_compass_is_refused() -> None:
    """REJECT: one semitone below the left hand's bottom."""
    with pytest.raises(AssertionError, match="OUT OF its instrument range"):
        assert_in_range(notes=[a_note(pitch=28, voice=1)], scoring=a_scoring(), where=_WHERE)


def check_a_note_in_an_unscored_voice_is_refused() -> None:
    """REJECT: voice == instrument, so a voice with no instrument is itself a generator bug."""
    with pytest.raises(AssertionError, match="unscored voice 2"):
        assert_in_range(notes=[a_note(pitch=60, voice=2)], scoring=a_scoring(), where=_WHERE)


def check_the_refusal_names_its_caller() -> None:
    """The message leads with `where`, so a violation points straight at the generator."""
    with pytest.raises(AssertionError, match=f"^{_WHERE}:"):
        assert_in_range(notes=[a_note(pitch=90, voice=0)], scoring=a_scoring(), where=_WHERE)
