"""The stretto of a SWEPT subject is the overlap alone: the follower stops where the leader's statement ends.

`counterpoint.stretto_tail.lead_line` carries a composed leader past its statement with the tail of cs1, which is by
construction cs1's CLOSING note, and the follower sounds to its own end, a delay after the leader's. Either way a
note lands in the bar after the statement, struck or held (operator, 2026-11-28: the E5 minim in
`C-8-6-0-9-3-H-1`, then the countersubject's F3 across the barline in `C-6-5-0-4-3-A-2`). A swept subject is a
demonstration of the overlap, so the leader is the bare statement and the follower is TRUNCATED at the leader's end:
its last note is cut at the bar line, and the notes that would follow are not sounded. Both voices end together and
nothing falls into the next bar. The entry planner and the entry renderer keep `lead_line` for the pieces they
compose; only the subject generator's certifier and demo read this module."""
from fractions import Fraction
from itertools import accumulate

from common.domain import GeneratedSubjectPair
from counterpoint.stretto_tail import StatedLine, companion_line
from counterpoint.subject_search_meterless import UNMETERED_GESTURE


def truncated(line: StatedLine, length: Fraction) -> StatedLine:
    """The part of *line* that sounds in its first *length*: the notes that start inside it, the last one cut short
    where it would run past."""
    assert length > 0, f"a truncated line keeps a positive length, got {length}"
    onsets = [Fraction(0), *accumulate(line.durations)][:-1]
    keep = sum(1 for onset in onsets if onset < length)
    durations = [min(value, length - onset) for onset, value in zip(onsets[:keep], line.durations[:keep])]
    return StatedLine(degrees=line.degrees[:keep], durations=tuple(durations), pitch_levels=line.pitch_levels[:keep],
                      alteration=None if line.alteration is None else line.alteration[:keep])


def stretto_companion(pair: GeneratedSubjectPair) -> StatedLine | None:
    """The line a stretto leader continues with: cs1's tail for a composed pair, None for a swept subject, whose
    stretto is the overlap alone (the leader is the bare statement and the follower is truncated)."""
    return None if pair.gesture == UNMETERED_GESTURE else companion_line(pair)
