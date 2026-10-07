# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A drawn part's HOME held (his R16, 2026-10-05: "a part's median held within a measured tolerance of its home";
docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S27).

A part's body median is the census's own home measure, the TIME-WEIGHTED median of what it sounds
(`common.time_weighted`), and its tolerance is its drawn home WINDOW (`PartHome.window`, the centre +- the formation's
authored half-width: "a fourth each side", set from Bach's spread). Measured on the trio census, 113 of 117 drawn
parts already sit inside it. The weave refuses a body that leaves it (`weave_realise.realise_notes`, the honest
refuse: the driver draws the next subject), and the plan-fidelity P4 check reads the same function on the final notes.
"""
from collections.abc import Sequence
from fractions import Fraction
from typing import Protocol

from common.domain_part_homes import PartHomes
from common.time_weighted import weighted_quantile

_MEDIAN: float = 0.5


class _Sounding(Protocol):
    voice: int
    pitch: int
    onset: Fraction
    duration: Fraction


def home_outliers(*, notes: Sequence[_Sounding], homes: PartHomes, end: Fraction
                  ) -> tuple[tuple[int, float, tuple[int, int]], ...]:
    """(part, its time-weighted body median, its home window) for every drawn part whose median over the notes
    attacking before *end* (the body) lies outside its window; empty when every drawn part is at home, or nothing is
    drawn."""
    out: list[tuple[int, float, tuple[int, int]]] = []
    for home in homes.homes:
        pairs: list[tuple[int, float]] = [(n.pitch, float(n.duration)) for n in notes
                                          if n.voice == home.part and n.onset < end]
        if not pairs:
            continue
        median: float = weighted_quantile(pairs, _MEDIAN)
        lo, hi = home.window
        if not lo <= median <= hi:
            out.append((home.part, median, home.window))
    return tuple(out)
