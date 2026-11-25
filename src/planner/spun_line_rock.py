"""The ROCK in the second voice's solve (built for the drawn bass, deleted with the praeludium; design C, `output/nvoice_parts/bass/design_c.md` S3, S8; Bob
2026-10-01: D_7 b11 D3-A3-D3-A3, G_4 b13 B2-F3 x5): the state that prices a pitch-class see-saw or pivot on the
`seesaw` tier (`planner.spun_line_tiers`), carried by `planner.spun_line_skeleton`'s solve, seeded across a span seam
by `planner.spun_line_ahead.rock_seed`. Split from the tiers for M008."""
from __future__ import annotations

from collections.abc import Sequence

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.spun_line_weights import W

# The ROCK state of the solve (design C, `output/nvoice_parts/bass/design_c.md` S3): the pitch classes of the
# two previous notes and whether each was a RETURN (its pitch class the one two before, not the one just before);
# `ROCK_NONE` where no note is known. The peer carries `()`: its state space is unchanged.
ROCK_NONE: int = -1
Rock = tuple[int, int, bool, bool] | tuple[()]
ROCK_START: Rock = (ROCK_NONE, ROCK_NONE, False, False)
# The notes a rock reads back: a pivot x-y-x-z-x is five, so the four before a note decide its charge.
ROCK_SEED_NOTES: int = 4


def rock_step(*, rock: Rock, midi: int, model_saw: bool, model_pivot: bool) -> tuple[int, Rock]:
    """(the `seesaw` charge, the next rock) of a note at *midi* (design C S3, Bob 2026-10-01: D_7 b11 D3-A3-D3-A3, G_4
    b13 B2-F3 x5). A note ROCKS where it returns to the pitch class two back and the note before it returned too (a
    see-saw, x-y-x-y) or the note two back did (a pivot, x-y-x-z-x). Pitch classes, so an octave-displaced D-A-D'-A
    rocks; a one-pitch-class octave alternation (BWV 850's own idiom) never returns and is free. Charged unless the
    drawn model rocks there itself (*model_saw* / *model_pivot*, `drawn_rocks`): Bach wrote it. The peer: no rock, no
    charge."""
    if not rock:
        return 0, rock
    pc1, pc2, r1, r2 = rock
    pc: int = midi % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 midi -> pitch class
    ret: bool = pc2 != ROCK_NONE and pc == pc2 and pc != pc1
    rocks: bool = ret and ((r1 and not model_saw) or (r2 and not model_pivot))
    return int(rocks) * W["seesaw"], (pc, pc1, ret, r1)


def _drawn_return(drawn: Sequence[int | None], i: int) -> bool:
    """Whether the drawn contour itself returns at onset *i* to the pitch class two back (and not by octaves)."""
    if i < 1 or drawn[i] is None or drawn[i - 1] is None:
        return False
    return (drawn[i - 1] + drawn[i]) % PIECE_OCTAVE_SEMITONES == 0 and drawn[i] % PIECE_OCTAVE_SEMITONES != 0  # lawcheck: L028 interval class


def drawn_rocks(drawn: Sequence[int | None], i: int) -> tuple[bool, bool]:
    """(the model's own see-saw, its own pivot) at onset *i*: its contour returns at *i* and at i-1, or at i-2."""
    here: bool = _drawn_return(drawn, i)
    return here and _drawn_return(drawn, i - 1), here and _drawn_return(drawn, i - 2)
