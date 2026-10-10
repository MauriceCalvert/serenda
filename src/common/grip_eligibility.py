"""Which onsets of a bar may carry a GRIP (docs/Tier3_Design/scarlatti_grips/design.md S6.3).

The ONE definition the miner (`analysis.keyboard_grips`), the grip planner and `FigurePlan` read, so a mined rate and a
planned grip count the same onsets (L017). An onset is ELIGIBLE when it lies on the grip grid and its value -- the time
to the bar's next onset, or to the bar line -- is at least the shortest grip value. The grid and the value are the
mined table's (`eligible: {grid, shortest}` per metre in `data/mined/scarlatti_binary/grip_plan.yaml`; 3/8: the 8th,
both): Scarlatti's chords sit on the 8th grid on 8th-or-longer values (W1-07 a-b, W1-02 b).
"""
from __future__ import annotations

from fractions import Fraction
from itertools import accumulate


def is_eligible(*, offset: Fraction, value: Fraction, grid: Fraction, shortest: Fraction) -> bool:
    """Is an onset *offset* into its bar, lasting *value* to the next onset or the bar line, eligible?"""
    assert grid > 0 and shortest > 0 and value > 0, f"grid {grid}, shortest {shortest}, value {value}: all positive"
    return offset % grid == 0 and value >= shortest


def _offsets(cell: tuple[Fraction, ...]) -> list[Fraction]:
    return [Fraction(0), *accumulate(cell)][:len(cell)]


def eligible_indices(cell: tuple[Fraction, ...], *, grid: Fraction, shortest: Fraction) -> tuple[int, ...]:
    """Indices of *cell*'s onsets (its durations, from the downbeat) on *grid* whose value is at least *shortest*."""
    return tuple(i for i, (o, v) in enumerate(zip(_offsets(cell), cell))
                 if is_eligible(offset=o, value=v, grid=grid, shortest=shortest))


def cell_signature(cell: tuple[Fraction, ...], *, grid: Fraction, shortest: Fraction) -> tuple[Fraction, ...]:
    """The offsets of *cell*'s eligible onsets: the SIGNATURE its bar is looked up by in the grip table."""
    offsets: list[Fraction] = _offsets(cell)
    return tuple(offsets[i] for i in eligible_indices(cell, grid=grid, shortest=shortest))


def table_key(values: tuple[Fraction, ...] | tuple[int, ...]) -> str:
    """A bar's SIGNATURE (its eligible onsets' offsets) or a gripped subset (positions in the signature) as the grip
    table keys its `subsets`: `"0,1/8,1/4"`, `"0,2"`."""
    return ",".join(str(v) for v in values)
