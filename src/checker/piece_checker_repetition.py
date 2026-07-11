"""Literal-repeat HARD check for the piece checker (operator ruling 2026-07-11).

The same set of notes (>= 2 distinct pitches -- a single held pitch / pedal is exempt)
played IDENTICALLY 3+ times in a row is a hard fault, not merely a repetition-gate
warning. This reuses the loop scanner (checker.repetition in ``hard`` mode) and maps its
per-voice loops onto error-kind PieceFaults. A broken-chord prelude over CHANGING harmony
is spared automatically: its pitches change bar to bar, so it is never a LITERAL loop --
only a literally identical repeat bites (repetition.py study, 250 real Bach pieces).
"""

from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.repetition import find_loops
from common.domain import Note
from theory.metre import bar_length


def _check_literal_repeats(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[PieceFault]:
    """One `literal_repeat` error per voice run that repeats an identical (pitch,
    duration) cell >= 3 times (hard mode); empty when the surface never literally
    triples."""
    bl: Fraction = bar_length(metre=metre)
    return [
        PieceFault(
            kind="literal_repeat",
            onset=(warning.start_bar - 1) * bl,
            voices=(warning.voice,),
            detail=warning.detail,
        )
        for warning in find_loops(by_voice=by_voice, metre=metre, hard=True)
    ]
