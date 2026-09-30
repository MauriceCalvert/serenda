# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""A subject's CLOSE: its last two notes before the answer, and their speed-normalised values
(subject_quality_first.md, addendum A5, 2026-09-29). Pure; `extract_subject_openings` calls it and
`subject_close_census` counts it.

The FINAL is the subject's last note, `extract_subject_extent.subject_ending`: the part's single-line note last
before answer_onset, read UNCAPPED. The LEAD is the line's note before it. Their values are the DB's Duration
values (the inter-onset interval, or a shorter notated value) speed-normalised by the factor that normalises
the head (subject_extract.scale_factor over the part's opening bars), so a close is read in the note values
of the head it ends. A subject whose end is unknown has no close, and neither has one whose only note before
the answer is its first: None, counted by the census, never defaulted.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from analysis.device.extract_subject_extent import subject_ending

if TYPE_CHECKING:
    from analysis.device.extract_subject_openings import OpeningNote


class SubjectClose(NamedTuple):
    """A subject's last two notes before the answer, and their speed-normalised values."""
    lead: OpeningNote           # the note before the final
    final: OpeningNote          # the subject's last note before answer_onset
    lead_value: Fraction        # the lead's Duration, speed-normalised like the head's values
    final_value: Fraction       # the final's Duration, speed-normalised like the head's values


def subject_close(line: Sequence[OpeningNote], answer_onset: Fraction | None, factor: int) -> SubjectClose | None:
    """The close of the subject the single *line* states before *answer_onset*, its values scaled by *factor*;
    None when the subject's end is unknown or the end is its first note."""
    assert factor >= 1, f"a speed factor of {factor} normalises nothing: pass subject_extract.scale_factor's"
    final: OpeningNote | None = subject_ending(line, answer_onset)
    if final is None:
        return None
    before: list[OpeningNote] = [note for note in line if note.onset < final.onset]
    if not before:
        return None
    return SubjectClose(lead=before[-1], final=final, lead_value=before[-1].value * factor,
                        final_value=final.value * factor)
