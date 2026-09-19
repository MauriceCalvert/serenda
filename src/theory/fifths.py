"""Distance on the circle of fifths, over pitch classes. The tree's ONE such arithmetic.

`planner.climax_placement.fifths_distance` answered this for the planner, in KEY NAMES; the
analysis layer needs the same measure to say which key area of a mined movement is a
movement's far point (`analysis.form.journey_stations`), and analysis sits UPSTREAM of the
planner -- nothing under `src/analysis` imports `planner.*`, and adding that edge to reach
one arithmetic would invert the layering the tree states. So the arithmetic moved down here,
to `theory/`, which both layers already import, and the planner's function became a wrapper
that parses its key names (A007: one home, two spellings of the caller's input).

`theory/metre.py` sits at its statement cap, so this is its own module rather than a
function added there.
"""
from __future__ import annotations

_SEMITONES_PER_FIFTH: int = 7
_PITCH_CLASSES: int = 12


def fifths_distance_pc(*, pc: int, home_pc: int) -> int:
    """How far pitch class *pc* sits from *home_pc* on the circle of fifths, 0..6.

    The shorter way round, so a dominant and a subdominant are both 1. MODE is deliberately
    not part of it: a relative minor sits at the same remove as its major, and counting the
    mode as extra distance would rank the relative minor above a genuine flat-side arrival.

    Seven is its own inverse modulo twelve (7 x 7 = 49 = 1), so the number of fifths that
    reaches a semitone offset is that offset times seven -- the closed form of the search
    the planner's version ran.
    """
    assert 0 <= pc < _PITCH_CLASSES, f"pitch class out of range: {pc}"
    assert 0 <= home_pc < _PITCH_CLASSES, f"home pitch class out of range: {home_pc}"
    steps: int = (pc - home_pc) % _PITCH_CLASSES
    fifths: int = (steps * _SEMITONES_PER_FIFTH) % _PITCH_CLASSES
    return min(fifths, _PITCH_CLASSES - fifths)
