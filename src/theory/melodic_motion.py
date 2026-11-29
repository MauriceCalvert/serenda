"""The class of a move from one note of a strand to the next -- the MELODIC motion vocabulary.

`docs/Tier3_Design/cello_prelude.md` S19, and the sibling of `theory.root_motion` (which classes a move
from one chord ROOT to the next). ONE definition, read by the cello-prelude strands mine
(`tools/research/mine_cello_prelude_strands.py` publishes `figure_level.<strand>.motion.by_class` on it). The weave's
upper strand drew its window-to-window moves from that very table until the weave was deleted
(`docs/Tier3_Design/cello_prelude_passage.md` S5.5); the strands mine stays, a source of the census the shared
walk grammar is promoted from.

A move is classed by the semitones from one pitch to the next, SIGNED: `same` for no move at all, and
otherwise `up_` or `down_` before the size's name -- 1-2 a step, 3-4 a third, 5 a fourth, 6 a tritone, 7 a
fifth, 8-9 a sixth, 10-11 a seventh, 12 an octave, anything wider `beyond_octave`. The COARSE class the
two strands are tied by is the same table read three ways: no move, a step, or a leap (everything else),
so the fine and the coarse vocabulary cannot drift apart the way two constants would.
"""
from __future__ import annotations

from common.constants import PIECE_STEP_MAX_SEMITONES

SAME: str = "same"
STEP: str = "step"
LEAP: str = "leap"
BEYOND_OCTAVE: str = "beyond_octave"
# The coarse vocabulary, in the order the mines and the models publish it.
COARSE_CLASSES: tuple[str, ...] = (SAME, STEP, LEAP)
# Each size name and the largest interval that takes it; anything wider is `beyond_octave`.
SIZE_NAMES: tuple[tuple[int, str], ...] = (
    (0, SAME), (PIECE_STEP_MAX_SEMITONES, STEP), (4, "third"), (5, "fourth"), (6, "tritone"), (7, "fifth"),
    (9, "sixth"), (11, "seventh"), (12, "octave"))


def size_name(size: int) -> str:
    """The unsigned name of an interval of `size` semitones."""
    assert size >= 0, f"an interval size is unsigned, got {size}"
    return next((name for limit, name in SIZE_NAMES if size <= limit), BEYOND_OCTAVE)


def motion_class(interval: int) -> str:
    """The signed class of a move of `interval` semitones: `same`, or `up_`/`down_` and the size's name."""
    name = size_name(abs(interval))
    if interval == 0:
        return name
    return f"{'up' if interval > 0 else 'down'}_{name}"


def coarse_class(interval: int) -> str:
    """The three-way class the two strands are tied by, direction dropped."""
    return _coarse_of_size_name(size_name(abs(interval)))


def _coarse_of_size_name(name: str) -> str:
    return name if name in (SAME, STEP) else LEAP
