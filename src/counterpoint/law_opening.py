# Degree convention: 1-based (tonic=1, leading tone=7)

"""The fugal-subject opening-degree contract (frame parameter, not a legality law).

A fugal subject opens on a fixed scale degree -- the tonic (1) or the dominant (5), per
the brief's opening_degree. This is the subject CONTRACT the downstream demo writer and
answer transform rely on (subject_writer asserts subject_degrees[0] == brief.opening_
degree), so it is a frame parameter like the harmonic skeleton, not a melodic taste the
selection layer would merely reorder. Applied only when the frame sets opening_degree;
otherwise the opening is free (the pure legal set).
"""

from counterpoint.frame import VOICE_SUBJECT
from counterpoint.model_grid import GridModel
from counterpoint.counterpoint_spelling import _POS_SCAN_HI, _POS_SCAN_LO


def add_opening_degree(gm: GridModel, degree: int) -> None:
    """Constrain the subject's first note to *degree*. Restricts the diatonic position
    at (voice 0, cell 0) to those whose degree matches -- intersecting the cell's
    spelling table, so no modulo variable is needed (Python's % handles negatives)."""
    assert 1 <= degree <= 7, f"opening_degree {degree} outside [1,7]"
    # p % 7 is the 0-based degree of a staff position; degree - 1 folds the 1-based degree to
    # the same frame -- both diatonic-position units, no unit crossing.
    allowed = [(p,) for p in range(_POS_SCAN_LO, _POS_SCAN_HI + 1) if p % 7 == degree - 1]  # lawcheck: L028 diatonic-position units only
    gm.model.add_allowed_assignments([gm.pos[VOICE_SUBJECT][0]], allowed)
