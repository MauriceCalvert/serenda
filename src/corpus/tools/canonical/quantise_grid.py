"""Grid recognition over integer ticks (population design S4a).

An onset either FITS a grid or it does not -- there is no epsilon and no snapping
("recognition reads the rational a value already is"). Over ticks the test is exact
divisibility: the onset's position in whole notes is tick/(4*ppq), so it fits a grid
of G divisions per whole note iff tick*(G/4) is a multiple of ppq.

Offset therefore always equals rawOffset: ticks are exact, so the old build's
713,691 moved onsets were float-noise repairs of the importer's arithmetic, a class
that cannot exist here. The grid is a QUALITY signal (how well-typeset the source
is), never a licence to move a note.

**A structural consequence worth knowing before reading the column.** When ppq
divides 960 -- which covers ppq 480, 240, 120, 96, 192 and 960, the bulk of the
corpus -- one tick is an exact multiple of a coarse-grid step, so EVERY onset of
such a source fits `coarse` and its `onsets_displaced` is 0 by construction, not by
merit. The signal discriminates only for the other ppq values (1024, 384, 360, 600,
1440, 16384 all appear in the corpus). This is honest rather than useless: an
integer-tick source at ppq 480 genuinely cannot carry an off-grid onset, and the
old build's flagging of such files was measuring its own float arithmetic.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.canonical.canonical_constants import GRID_COARSE, GRID_FINE

_WHOLE_PER_QUARTER = 4        # a whole note is 4 quarters, so 4*ppq ticks

COARSE, FINE, OFF = "coarse", "fine", "off"


def onset_grid_fit(*, onset_tick: int, ppq: int) -> str:
    """Which grid the onset sits on exactly: 'coarse' | 'fine' | 'off'."""
    assert ppq > 0, f"ppq must be positive, got {ppq}"
    if onset_tick * (GRID_COARSE // _WHOLE_PER_QUARTER) % ppq == 0:
        return COARSE
    if onset_tick * (GRID_FINE // _WHOLE_PER_QUARTER) % ppq == 0:
        return FINE
    return OFF


def whole_notes(*, tick: int, ppq: int) -> Fraction:
    """A tick position in whole notes, exactly."""
    assert ppq > 0, f"ppq must be positive, got {ppq}"
    return Fraction(tick, _WHOLE_PER_QUARTER * ppq)


def distance_to_fine_grid(*, onset_tick: int, ppq: int) -> Fraction:
    """Distance in whole notes from the onset to the nearest fine-grid point."""
    exact = whole_notes(tick=onset_tick, ppq=ppq) * GRID_FINE
    nearest = round(exact)
    return abs(exact - nearest) / GRID_FINE
