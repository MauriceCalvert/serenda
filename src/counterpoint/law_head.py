# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The head-first contract: pin an abstract head as the subject's opening (design
S11.4/S11.6 -- the frame parameter, not a legality law).

The head is metre-free until here: pinning realises it on the frame's fixed cell grid.
Its onsets and durations become the subject's opening attack pattern (the note after the
head starts exactly at the head's end, so the head's last duration is honoured), and its
pitch-level SHAPE becomes constraints on the diatonic-position differences -- register
stays free within the compass, and the absolute degrees follow from the opening-degree
contract (law_opening) plus the shape, because the head pool builds shapes from the same
start degree. The tail and the countersubject remain entirely free: the solver grows
them to fill the whole-note budget under the legality laws.
"""

from fractions import Fraction

from counterpoint.frame import VOICE_SUBJECT
from counterpoint.head import Head
from counterpoint.model_grid import GridModel


def _onset_cells(head: Head, unit: Fraction) -> tuple[list[int], int]:
    """(attack cell per head note, head span in cells). Asserts the head sits on the
    frame's grid -- a pool head always does (its durations are window-legal)."""
    cells: list[int] = []
    pos: Fraction = Fraction(0)
    for dur in head.durations:
        cell: Fraction = pos / unit
        assert cell.denominator == 1, (
            f"head onset {pos} is off the {unit} grid; head durations must be "
            f"window-legal multiples of the grid unit"
        )
        cells.append(int(cell))
        pos += dur
    span: Fraction = pos / unit
    assert span.denominator == 1, f"head span {pos} is off the {unit} grid"
    return cells, int(span)


def add_head(gm: GridModel, head: Head) -> None:
    """Pin *head* as the subject's opening: its attack pattern over the head span, a
    fresh attack at the head's end (when a tail exists), and its pitch-level contour."""
    m = gm.model
    onsets, span = _onset_cells(head=head, unit=gm.geom.unit)
    assert span <= gm.n_cells, (
        f"head spans {span} cells but the frame has {gm.n_cells}; filter oversize "
        f"heads before building the frame (frame.__post_init__ guards this too)"
    )
    onset_set: frozenset[int] = frozenset(onsets)
    for c in range(span):
        m.add(gm.attack[VOICE_SUBJECT][c] == (1 if c in onset_set else 0))
    if span < gm.n_cells:
        m.add(gm.attack[VOICE_SUBJECT][span] == 1)
    for k in range(1, len(onsets)):
        delta: int = head.pitch_levels[k] - head.pitch_levels[0]
        m.add(gm.pos[VOICE_SUBJECT][onsets[k]] == gm.pos[VOICE_SUBJECT][0] + delta)
