"""The source's gate model: its articulation constant and whether that constant means
anything (population design S4b; operator ruling D6, 2026-07-28).

A sequencer writes each gate a fixed shortfall below the IOI; that shortfall is the
source's articulation constant, and it is what makes the rest branch's estimate
`gate + delta` legitimate. But a large minority of the corpus has no such constant --
measured: at least 19.3% of files, whose modal shortfall is negative (overlapping
legato: 27 sources, BWV777 at -60 ticks of ppq 240), or not a unit fraction of a whole
note, or shared by fewer than half the pairs.

**A constant the model itself calls meaningless may never mint confidence.** So an
irregular source contributes delta = 0 to the arithmetic AND forces every
gate-consulting recovery to `durationDoubt = 1` (quantise_duration). The stored
`gate_constant` says which regime the source is in: NULL nothing measured, -1
irregular, 0 no shortfall, else the shortfall's whole-note denominator (the
fingerprint of the writing tool -- 192, 480 and 1920 are the measured classes).
"""
from __future__ import annotations

import collections
from dataclasses import dataclass
from fractions import Fraction

from corpus.tools.canonical.quantise_grid import whole_notes

# A mode shared by fewer than half the pairs is not a constant, it is the most common
# value in a spread -- exactly the "duration-weighted mean" mistake one level down.
_VALID_SHARE = Fraction(1, 2)
IRREGULAR = -1


@dataclass(frozen=True)
class GateModel:
    delta: int             # ticks the estimator may use; 0 whenever `valid` is False
    valid: bool
    constant: int | None   # the tEncoding.gate_constant column


def modal_shortfall(shortfalls: tuple[int, ...]) -> int:
    """The modal (IOI - gate) in ticks; 0 when there is nothing to measure.

    Ties break on the shortfall CLOSEST TO ZERO: articulation is a small constant a
    sequencer subtracts, so the smaller correction is the conservative reading, and on
    a corpus that also holds overlapping-gate sources (negative shortfalls)
    "smallest" must mean smallest in magnitude, not most negative.
    """
    if not shortfalls:
        return 0
    counts = collections.Counter(shortfalls)
    best = max(counts.values())
    return min((v for v, n in counts.items() if n == best), key=lambda v: (abs(v), v))


def gate_model(*, shortfalls: tuple[int, ...], ppq: int) -> GateModel:
    """Measure the source's articulation constant and judge whether it is one."""
    if not shortfalls:
        return GateModel(delta=0, valid=False, constant=None)
    delta = modal_shortfall(shortfalls)
    share = Fraction(shortfalls.count(delta), len(shortfalls))
    if share < _VALID_SHARE or delta < 0:
        return GateModel(delta=0, valid=False, constant=IRREGULAR)
    if delta == 0:
        return GateModel(delta=0, valid=True, constant=0)
    fraction = whole_notes(tick=delta, ppq=ppq)
    if fraction.numerator != 1:
        return GateModel(delta=0, valid=False, constant=IRREGULAR)
    return GateModel(delta=delta, valid=True, constant=fraction.denominator)
