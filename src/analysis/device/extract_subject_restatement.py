# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The IMITATION test of the voice-faithful opening read: does a line RESTATE an opening?
(subject_quality_first.md P2; split from `extract_subject_openings` at the seam the design names.)

A restatement is the opening's rhythm and shape heard again in another part: the same attack gaps, exactly,
and the same diatonic intervals, except that the FIRST interval may differ by one step. That one step is the
tonal answer's adjustment (a fifth answered by a fourth at the head), which is still Bach imitating the
subject; any other difference is a different figure.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from itertools import takewhile
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from analysis.device.extract_subject_openings import OpeningNote

# How far a restatement's first interval may stray, in diatonic steps: a tonal answer's one-step adjustment.
_TONAL_ANSWER_STEPS: int = 1


def _contour(notes: Sequence[OpeningNote]) -> tuple[list[int], list[Fraction]]:
    """The diatonic interval and the attack gap from each note to the next."""
    return ([after.pos - before.pos for before, after in zip(notes, notes[1:])],
            [after.onset - before.onset for before, after in zip(notes, notes[1:])])


def _answers(opening: tuple[list[int], list[Fraction]], candidate: Sequence[OpeningNote]) -> bool:
    """Whether *candidate* restates the opening whose contour is *opening*: equal gaps, equal intervals
    past the first, and a first interval within a tonal answer's step of the opening's."""
    steps, gaps = opening
    got_steps, got_gaps = _contour(candidate)
    return (got_gaps == gaps and got_steps[1:] == steps[1:]
            and abs(got_steps[0] - steps[0]) <= _TONAL_ANSWER_STEPS)


def restates(opening: Sequence[OpeningNote], line: Sequence[OpeningNote], *, after: Fraction,
             limit: Fraction) -> Fraction | None:
    """The onset at which *line* first restates *opening*, starting strictly after *after* and before
    *limit*; None when it never does. *line* is in onset order."""
    assert len(opening) > 1, f"an opening of {len(opening)} note has no interval to restate"
    width: int = len(opening)
    contour: tuple[list[int], list[Fraction]] = _contour(opening)
    starts = takewhile(lambda i: line[i].onset < limit, range(len(line) - width + 1))
    return next((line[i].onset for i in starts
                 if line[i].onset > after and _answers(contour, line[i:i + width])), None)
