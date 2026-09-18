"""The line's BACKWARD PASS (S4a, `docs/Tier3_Design/cello_prelude.md` S8.15): can this tile be left?

A seam is a JOIN, so a tile is constrained at both ends, and a window-by-window draw that weighs only the seam
it arrives by paints the line into a corner: it seats a tile ending two octaves above the next bar's bass, and
the window after it has nothing the family would ever play. The walk and the bass already solve this shape of
problem by EXACT conditioned sampling (`solo_line_walk`, `solo_line_bass`), and the line takes the same
treatment: a backward pass weighs every way of finishing the piece from each tile, and the forward draw takes
each tile in proportion to its own weight times that.

The state is the tile's LAST NOTE -- the only thing the seam after it reads -- and the chain runs over the
window's NEW SHAPES, the fillings that are offered whatever came before. An exact repeat and a re-fit are
weighed through the same sum at draw time, so a move that only a predecessor makes possible is never worth
less than it should be. Weights are rescaled window by window; only their ratios matter.
"""
from __future__ import annotations

from composition_model.solo_line_seam import SeamWeights, weight


def onward(*, seams: SeamWeights, last: int, firsts: tuple[int, ...], tail: list[float]) -> float:
    """The weight of finishing the piece from a tile ending on `last`, given the window after it: each of its
    fillings as the family seams onto it, times the weight of finishing from that filling."""
    return sum(weight(seams=seams, seam=first - last) * onto for first, onto in zip(firsts, tail))


def tails(*, firsts: list[tuple[int, ...]], ends: list[tuple[int, ...]],
          seams: SeamWeights) -> list[list[float]]:
    """Per sounding window, per new shape it offers, the rescaled weight of finishing the piece from it."""
    assert firsts and len(firsts) == len(ends), f"{len(firsts)} first notes against {len(ends)} last ones"
    out: list[list[float]] = [[1.0] * len(ends[-1])]
    for index in range(len(ends) - 2, -1, -1):
        found = [onward(seams=seams, last=last, firsts=firsts[index + 1], tail=out[0]) for last in ends[index]]
        top = max(found, default=0.0)
        assert top > 0, (f"no line leaves window {index} for the one after it: every tile the model offers "
                         f"there ends where the family never seams away from (ends {sorted(set(ends[index]))})")
        out.insert(0, [found / top for found in found])
    return out
