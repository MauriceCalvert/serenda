"""The stretto leader of a SWEPT subject: it holds its closing note through the overhang.

`counterpoint.stretto_tail.lead_line` continues the leader past its statement with the tail of cs1, which is by
construction cs1's CLOSING note: the leader closes on its own last note and then closes again a bar later, a second
cadence in the middle of a section, struck alone on the next bar's downbeat (operator, 2026-11-28: the E5 minim in
`C-8-6-0-9-3-H-1`). A swept subject is a demonstration, not a composed entry, so its leader simply holds the last
note of its statement for as long as the follower overhangs, and both voices release together: no new attack
falls in the bar after the statement. The entry planner and the entry renderer keep `lead_line` for the pieces
they compose; only the subject generator's certifier and demo read this module."""
from fractions import Fraction

from common.domain import GeneratedSubjectPair
from counterpoint.stretto_tail import StatedLine, companion_line
from counterpoint.subject_search_meterless import UNMETERED_GESTURE


def held_line(subject: StatedLine, delay: Fraction) -> StatedLine:
    """*subject* with its last note lengthened by *delay*: the leader that holds on while the follower finishes."""
    assert delay > 0 and subject.durations, f"a held leader needs a delay above zero and a statement, got {delay}"
    return StatedLine(degrees=subject.degrees, durations=(*subject.durations[:-1], subject.durations[-1] + delay),
                      pitch_levels=subject.pitch_levels, alteration=subject.alteration)


def stretto_companion(pair: GeneratedSubjectPair) -> StatedLine | None:
    """The line a stretto leader continues with: cs1's tail for a composed pair, None (hold the closing note)
    for a swept subject."""
    return None if pair.gesture == UNMETERED_GESTURE else companion_line(pair)
