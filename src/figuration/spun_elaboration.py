"""Developing variation for the spun figure (elaboration_rhetoric.md #1/#4).

A competent baroque fortspinnung does not tile ONE cell at one speed through every bar -- that reads
as "terribly predictable". It elaborates the material: the figure BREATHES, its rhythm develops, its
texture varies. This module owns the figure's developing-variation transforms, applied per bar by the
spun renderer when a span opts in (``FigurationSpec.elaborate``); a non-elaborate span is byte-
identical (the base cell every bar), so genres that have not opted in are untouched.

Kept out of ``figuration_spun_cell`` (already a large realizer module) so the elaboration vocabulary
grows in its own home (rhythm now; the texture/harmony levers of the same redesign land alongside).
"""
from common.domain import GestureCell

# The figure BREATHES: most bars spin at the cell's base speed, but every _RELIEF_PERIOD-th bar
# AUGMENTS the cell (its notes _AUGMENT x longer) for a rhythmic relief bar -- the periodic breath a
# real fortspinnung takes (BWV 888's busy-busy-calm `s e s s e s`, BWV 860's 32nd/8th alternation),
# not a uniform ribbon. Position-driven (V001) so it stays deterministic (A005).
_RELIEF_PERIOD: int = 3
_AUGMENT: int = 2   # a relief bar's notes are this many times longer (a 16th figure breathes in 8ths)


def bar_rhythm_cell(*, cell: GestureCell, bar: int) -> GestureCell:
    """The cell as it spins in THIS (1-based) bar: the base rhythm on a running bar, or an AUGMENTED
    variant (notes _AUGMENT x longer, so the bar breathes with fewer, slower notes) on a periodic
    relief bar. Developing variation of the FIGURE'S rhythm (elaboration_rhetoric.md #1/#4) -- the
    intervals are untouched, only the durations scale, so the figure's shape stays recognisable but
    its surface is no longer a uniform running ribbon. Pure and deterministic."""
    if bar % _RELIEF_PERIOD != 0:
        return cell
    return GestureCell(
        intervals=cell.intervals, durations=tuple(d * _AUGMENT for d in cell.durations))
