"""The one re-strike counter (counterpoint.line_restrikes; subject_quality_first.md P1(b)): adjacent notes at an
equal pitch level AND an equal alteration, so a same-letter chromatic step is a move and never a re-strike."""
import pytest

from counterpoint.line_restrikes import restrikes, sounding_pitches


def check_a_same_letter_chromatic_step_is_no_restrike() -> None:
    """G then G-sharp: one pitch level, a changed alteration -- two MIDI pitches, 0 re-strikes."""
    assert restrikes([4, 4], [0, 1]) == 0


def check_an_equal_level_and_alteration_is_one_restrike() -> None:
    """MUST-REJECT: G then G is a re-strike, and so is G-sharp then G-sharp."""
    assert restrikes([4, 4], [0, 0]) == 1
    assert restrikes([4, 4], [1, 1]) == 1


def check_no_alteration_is_all_natural() -> None:
    """alteration None reads every note natural, exactly as an all-zero alteration."""
    levels: list[int] = [0, 0, 4, 4, -2, -2, 2, 2, 2, 0]
    assert restrikes(levels, None) == restrikes(levels, [0] * len(levels)) == 5
    assert sounding_pitches([1, 2], None) == [(1, 0), (2, 0)]


def check_only_adjacent_notes_restrike() -> None:
    """A pitch that returns after another note is no re-strike: C D C counts 0."""
    assert restrikes([0, 1, 0], None) == 0


def check_a_misaligned_alteration_is_refused() -> None:
    """MUST-REJECT: an alteration list of another length than the levels is a malformed row, never padded."""
    with pytest.raises(AssertionError, match="alterations"):
        restrikes([0, 1, 2], [0, 0])
