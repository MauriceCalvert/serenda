"""The ONE count of RE-STRIKES in a line (R1, operator ruling 2026-09-29; subject_quality_first.md P1(b)).

A re-strike is two ADJACENT notes of one line that sound the same MIDI pitch. A line is written as diatonic
pitch levels plus a per-note alteration (the leading-tone raise, a chromatic inflection), and two notes sound
one MIDI pitch exactly when both agree -- so a same-letter chromatic step (G then G-sharp: one level, a changed
alteration) is a MOVE, not a re-strike. Every site that caps or reports re-strikes counts with `restrikes`: the
listener-fault ledger (subject_generator.subject_faults), and the library sweep's R1 refusals and gates, so they
cannot disagree about what the operator heard ("4 hammers", of prize_C_42_09). The cap itself is
common.constants.LIBRARY_LINE_RESTRIKE_MAX.

`sounding_pitches` is the one reading of "a MIDI pitch" as an equal (level, alteration) pair, shared with the
ledger's one-pitch-on-half-the-notes flag.
"""
from collections.abc import Sequence


def sounding_pitches(pitch_levels: Sequence[int], alteration: Sequence[int] | None) -> list[tuple[int, int]]:
    """Each note's sounding pitch as its (pitch level, alteration) pair. A line with no alteration (None, as a
    manifest row without `subject_alteration` carries it) sounds every level natural."""
    alterations: list[int] = [0] * len(pitch_levels) if alteration is None else list(alteration)
    assert len(alterations) == len(pitch_levels), (
        f"a line of {len(pitch_levels)} pitch levels carries {len(alterations)} alterations: the two are "
        f"per-note and must be written together -- fix the row at its source")
    return list(zip(pitch_levels, alterations))


def restrikes(pitch_levels: Sequence[int], alteration: Sequence[int] | None) -> int:
    """How many notes re-strike the note before them: adjacent notes at an equal pitch level AND an equal
    alteration. G then G-sharp counts 0; G then G counts 1; alteration None is all natural."""
    pitches: list[tuple[int, int]] = sounding_pitches(pitch_levels, alteration)
    return sum(1 for before, after in zip(pitches, pitches[1:]) if before == after)
