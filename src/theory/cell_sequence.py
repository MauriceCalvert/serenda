"""ONE definition of "a cell stated in sequence" (subject_quality_first.md P1(c); ruling Q3(a) 2026-09-29).

The operator heard prize_C_82_00 (G A B | E F G | C D E, then E G) as "a 3-note scale sequenced by thirds", and
ruled that no cell -- the head's or a fresh one -- is stated three times in sequence
(common.constants.SEQUENCE_STATEMENTS_MAX). This module is the single reading of that sentence, shared by the
listener-fault ledger (subject_generator.subject_faults), and by the spin parser and the library composer's
refusal as they land, so the three cannot disagree about what was heard.

- A CELL is a run of 2 to 4 intervals. One interval is a step or a leap, not a figure, so it is never a cell;
  five or more is a phrase, not a cell.
- STATEMENTS are consecutive blocks of the cell's notes, each starting on the note after the previous block's
  last, at ONE constant transposition: every block lies the same signed number of levels from the block before
  it. A step of 0 (the same pitches again) is a statement too.
- A block whose ENTRY SEAM continues a monotone-step cell in its own direction is RUN CONTINUATION, never a
  statement: C D E F G A is a scale going on, not C D E sequenced up a fourth. Without this exclusion a plain
  line of steps reads as its own sequence, and the ledger would demote exactly the scale-and-run subjects Bach
  writes.

Levels are diatonic pitch levels; alteration plays no part (a sequence is heard in the diatonic shape).

`statements_in_sequence` is the same rule over ANY run of intervals: the spin parser
(analysis.device.spin_parse_cells) reads a restated HEAD, and a 6-note head is a 5-interval phrase, not a
cell. `chained_statements` is that rule held to a cell's size, the reading the ledger and the refusal count.
"""
from collections.abc import Sequence
from itertools import takewhile

# A cell's size in INTERVALS: one interval is a step or a leap, not a figure; past four it is a phrase.
_CELL_INTERVALS_MIN: int = 2
_CELL_INTERVALS_MAX: int = 4
CELL_SIZES: range = range(_CELL_INTERVALS_MIN, _CELL_INTERVALS_MAX + 1)
# A diatonic STEP, the unit a run moves by.
_STEP: int = 1


def diffs(levels: Sequence[int]) -> list[int]:
    """The signed interval from each level to the next, in diatonic steps."""
    return [after - before for before, after in zip(levels, levels[1:])]


def continues_run(cell: Sequence[int], seam: int) -> bool:
    """Whether a block of *cell* entered by the interval *seam* is RUN CONTINUATION: the cell moves by one
    diatonic step in one direction throughout, and the seam takes one more step the same way."""
    direction: int = cell[0]
    return abs(direction) == _STEP and all(step == direction for step in cell) and seam == direction


def _states(levels: Sequence[int], at: int, cell: Sequence[int], first: int) -> bool:
    """Whether the block at index *at* states *cell* as the next statement of the chain begun at *first*: its
    notes carry the cell's intervals and, past the first block, its seam is no run continuation and it lies
    the same number of levels from the block before it as the second block lies from the first."""
    width: int = len(cell) + 1
    if diffs(levels[at:at + width]) != list(cell):
        return False
    if at == first:
        return True
    transposition: int = levels[at] - levels[at - width]
    return (not continues_run(cell, levels[at] - levels[at - 1])
            and transposition == levels[first + width] - levels[first])


def statements_in_sequence(levels: Sequence[int], start: int, run: Sequence[int]) -> int:
    """How many consecutive statements of the interval *run* begin at note index *start*, by this module's
    one rule, for a run of any length (0 when the notes there do not carry it)."""
    assert run, "an empty interval run has no statement"
    width: int = len(run) + 1
    blocks = range(start, len(levels) - width + 1, width)
    return sum(1 for _ in takewhile(lambda at: _states(levels, at, run, start), blocks))


def chained_statements(levels: Sequence[int], start: int, cell: Sequence[int]) -> int:
    """How many consecutive statements of *cell* begin at note index *start* (0 when the notes there do not
    carry it)."""
    assert len(cell) in CELL_SIZES, (
        f"a cell has {_CELL_INTERVALS_MIN}..{_CELL_INTERVALS_MAX} intervals, got {list(cell)}: one interval is "
        f"a step or a leap, not a figure, and a longer run is a phrase")
    return statements_in_sequence(levels, start, cell)


def longest_sequence_statements(levels: Sequence[int]) -> int:
    """The most statements in sequence of any cell of the line, over every cell size and start (0 for a line
    too short to hold one cell)."""
    return max((chained_statements(levels, start, diffs(levels[start:start + size + 1]))
                for size in CELL_SIZES
                for start in range(len(levels) - size)), default=0)
