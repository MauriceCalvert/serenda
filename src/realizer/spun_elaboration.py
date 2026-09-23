"""Developing variation for the spun figure (elaboration_rhetoric.md #1/#4).

A competent baroque fortspinnung does not tile ONE cell at one speed through every bar -- that reads
as "terribly predictable". It elaborates the material: the figure BREATHES, its rhythm develops, its
texture varies. This module owns the figure's developing-variation transforms, applied per bar by the
spun renderer when a span opts in (``FigurationSpec.elaborate``); a non-elaborate span is byte-
identical (the base cell every bar), so genres that have not opted in are untouched.

Kept out of ``spun_cell`` (already a large realizer module) so the elaboration vocabulary
grows in its own home (rhythm now; the texture/harmony levers of the same redesign land alongside).
"""
from common.constants import FIGURE_RELIEF_AUGMENT
from common.domain import GestureCell

# The figure BREATHES: most bars spin at the cell's base speed, and a drawn few AUGMENT the cell
# (its notes FIGURE_RELIEF_AUGMENT x longer) for a rhythmic relief bar -- the breath a real
# fortspinnung takes (BWV 888's busy-busy-calm `s e s s e s`, BWV 860's 32nd/8th alternation),
# not a uniform ribbon. The factor lives in common.constants because the planner's relief gate
# must predict the augmented bar's onsets (relief_schedule, S10.4) and may not import this module.
#
# WHICH bars is no longer this module's decision, and is no longer a period. It was `bar %
# _RELIEF_PERIOD` with `_RELIEF_PERIOD = 3`: L028 family 2 (a modulus on a bar index selecting a
# musical value), D018 (a musical decision taken from a fixed number), 33% against the slice's
# measured 5.14% pooled / 2.4% median, and in exact phase with the carrier swap's (`bass_led_bars`) role
# period of 3 -- so every bass-led turn of the carrier swap landed on the thinned bar and the bass
# never received the running figure. The schedule is DRAWN per piece in the planner and carried on
# the spec (`planner.relief_schedule`, `planner_authority_measurements.md` S10,
# `vm_implementation.md` S4a P1a). DELETED, not re-valued: a coprime constant is the same defect at
# a luckier number, and the role period follows the swap ratio, so it would re-lock silently.
def bar_rhythm_cell(*, cell: GestureCell, bar: int,
                    relief_bars: "frozenset[int] | None") -> GestureCell:
    """The cell as it spins in THIS (1-based) bar: the base rhythm on a running bar, or an AUGMENTED
    variant (notes FIGURE_RELIEF_AUGMENT x longer, so the bar breathes with fewer, slower notes) on
    one of the planner's drawn relief bars. Developing variation of the FIGURE'S rhythm
    (elaboration_rhetoric.md #1/#4) -- the intervals are untouched, only the durations scale, so the
    figure's shape stays recognisable but its surface is no longer a uniform running ribbon. Pure
    and deterministic: the executor READS the schedule and never draws one (A005).

    An EMPTY schedule is a legal piece -- 26 of the 78 measured movements never relieve (S10) -- but
    an ABSENT one is a planner fault, so this refuses rather than reading None as "no relief"."""
    assert relief_bars is not None, (
        f"bar {bar} spins an `elaborate` span carrying no relief schedule. The planner must draw it "
        f"(`planner.relief_schedule.draw_relief_bars`) and carry it on `FigurationSpec.relief_bars`; "
        f"None means no draw happened, which is not the same fact as an empty schedule (a piece that "
        f"never breathes). Fix the planner."
    )
    if bar not in relief_bars:
        return cell
    return GestureCell(
        intervals=cell.intervals,
        durations=tuple(d * FIGURE_RELIEF_AUGMENT for d in cell.durations))
