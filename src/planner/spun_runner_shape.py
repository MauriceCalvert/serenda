"""CHORALE's SHAPE and VOICINGS (docs/Tier3_Design/figure_memory.md S3.3, S12.3; A.0 R16, R34; stage M1c, ported
from attempt 1): the cell read once as strands and ornaments, and every strand position set a statement may voice it
on.

- The SHAPE (`shape`, once per cell and role): the cell from its row's member over a root-position triad. A note on a
  chord tone of the home is a STRAND note (each distinct level a strand, ranked by pitch); every other note is an
  ORNAMENT, a diatonic offset from its nearest strand -- on a tie, the tied strand the next note reads (a statement's
  last note: the next statement's first), else the previous note's, else the lower.
- R34: each ornament is STEPPED or LEAPT -- leapt when the motion into it AND out of it each exceed one diatonic step,
  read cyclically as the tie rule reads it (its licence is `spun_runner_chorale._admits`').
- A VOICING is K strand positions on chord tones, strictly rising, each gap the home's +-1 chord step (never zero),
  the outer span at most the home's + 1; a statement's opening strand sits on the given opening.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import accumulate, product

from common.constants_figuration import DIATONIC_DEGREE_COUNT as _D

TRIAD: tuple[int, ...] = (0, 2, 4)       # the home's chord, and every arch window's (the arch plans triads)
STEP: int = 1                            # one diatonic step: the corpus boundary between a step and a leap


@dataclass(frozen=True)
class Shape:
    """The home's strand levels (low to high, K strands), each cell note's (strand rank, ornament offset), and each
    note's leapt flag (R34; a strand note's is False)."""
    strands: tuple[int, ...]
    notes: tuple[tuple[int, int], ...]
    leapt: tuple[bool, ...]


def chord_step(level: int) -> int:
    """A chord tone's index on the triad ladder (three per octave)."""
    return len(TRIAD) * (level // _D) + TRIAD.index(level % _D)


def shape(*, intervals: tuple[int, ...], member: int) -> Shape:
    levels = list(accumulate((member, *intervals)))
    strands = tuple(sorted({x for x in levels if x % _D in TRIAD}))

    def tied(x: int) -> list[int]:
        return [r for r, h in enumerate(strands) if abs(x - h) == min(abs(x - k) for k in strands)]
    ranks: list[int] = []
    for j, x in enumerate(levels):
        reads = [tied(levels[(j + 1) % len(levels)]), [ranks[-1]] if ranks else []]
        ranks.append(next((rs[0] for rs in reads if len(rs) == 1 and rs[0] in tied(x)), tied(x)[0]))
    n = len(levels)
    leapt = tuple(x % _D not in TRIAD and abs(x - levels[j - 1]) > STEP and abs(levels[(j + 1) % n] - x) > STEP
                  for j, x in enumerate(levels))
    return Shape(strands=strands, notes=tuple((r, x - strands[r]) for r, x in zip(ranks, levels)), leapt=leapt)


def voicings(sh: Shape, opening: int, base: int) -> list[tuple[int, ...]]:
    """Every strand position set with rank r0 on *opening* and each gap the home's +-1 chord step (never 0)."""
    r0, gaps = sh.notes[0][0], [chord_step(b) - chord_step(a) for a, b in zip(sh.strands, sh.strands[1:])]
    out = []
    for steps in product(*([g + d for d in (-1, 0, 1) if g + d > 0] for g in gaps)):
        idx = [chord_step(opening - base) + sum(steps[:r]) - sum(steps[:r0]) for r in range(len(sh.strands))]
        if idx[-1] - idx[0] <= sum(gaps) + 1:
            out.append(tuple(base + _D * (i // len(TRIAD)) + TRIAD[i % len(TRIAD)] for i in idx))
    return sorted(out)
