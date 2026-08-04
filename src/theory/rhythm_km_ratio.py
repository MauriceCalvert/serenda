"""Metre-relative kopfmotiv ratio instantiation (rhythm_km_templates split, M008).

A head rhythm is a metre-agnostic PROPORTION; these helpers derive the ratio from an
authored template and instantiate it onto the metre's 1/SLOTS grid (the largest fitting
scale). Re-imported by rhythm_km_templates, which owns the archetype catalogue and the
starvation-gated selection policy.
"""

import math
from fractions import Fraction

from theory.sg_constants import SLOTS_PER_WHOLE_NOTE, VALID_DURATIONS

# The tick lattice a scaled head duration must land on: VALID_DURATIONS in
# 1/SLOTS_PER_WHOLE_NOTE units. On the 16-slot grid this is {1,2,3,4,6,8} -- note the gaps
# (5 and 7 are unrepresentable), enforced as hard rejects (never rounds).
_VALID_SLOTS: frozenset[int] = frozenset(
    (d * SLOTS_PER_WHOLE_NOTE).numerator for d in VALID_DURATIONS
    if (d * SLOTS_PER_WHOLE_NOTE).denominator == 1
)
# This is the assert that CATCHES the two constants drifting apart, and it is why the generator
# tree binds `VALID_DURATIONS` to `GENERATOR_DURATIONS` rather than to the wider composed set:
# bind it to the composed set and the reinstated demisemiquaver fails here at import, because
# 1/32 does not land on a 1/16 lattice. Keep them one decision.
assert len(_VALID_SLOTS) == len(VALID_DURATIONS), (
    f"every generator duration must land on the 1/{SLOTS_PER_WHOLE_NOTE} grid; "
    f"got slots {sorted(_VALID_SLOTS)} for {sorted(VALID_DURATIONS)}"
)
_MAX_SLOT: int = max(_VALID_SLOTS)


def _ratio_of(pat: list[Fraction]) -> tuple[int, ...]:
    """The head's metre-agnostic proportion: its durations as slot-counts reduced by
    their gcd. e.g. [1/2,1/8,1/8] -> slots [8,2,2] -> (4,1,1)."""
    slots: list[int] = []
    for d in pat:
        s: Fraction = d * SLOTS_PER_WHOLE_NOTE
        assert s.denominator == 1, (
            f"template duration {d} is not a multiple of 1/{SLOTS_PER_WHOLE_NOTE}"
        )
        slots.append(s.numerator)
    g: int = math.gcd(*slots)
    return tuple(s // g for s in slots)


def _instantiate_on_grid(
    ratio: tuple[int, ...],
    *,
    min_zone: Fraction,
    km_dur_cap: Fraction,
    km_min: int,
    km_max: int,
    min_duration: Fraction,
) -> list[Fraction] | None:
    """The metre-native instantiation of one ratio: the LARGEST tick-scale t whose
    every element lands in VALID_DURATIONS AND whose total fits [min_zone, km_dur_cap]
    and note-count [km_min, km_max]. Returns None when no scale fits (never rounds off
    the grid). t ranges over 1..MAX_SLOT//max(ratio): any admissible t needs
    max(ratio)*t <= MAX_SLOT, so the bound is exact and the search finite."""
    n: int = len(ratio)
    if not km_min <= n <= km_max:
        return None
    best: list[Fraction] | None = None
    for t in range(1, _MAX_SLOT // max(ratio) + 1):  # ascending -> keep the largest
        slots: list[int] = [r * t for r in ratio]
        if any(s not in _VALID_SLOTS for s in slots):
            continue
        durs: list[Fraction] = [Fraction(s, SLOTS_PER_WHOLE_NOTE) for s in slots]
        total: Fraction = sum(durs, Fraction(0))
        if total < min_zone or total > km_dur_cap:
            continue
        if any(d < min_duration for d in durs):
            continue
        best = durs
    return best


def _dedup_in_order(patterns: list[list[Fraction]]) -> list[list[Fraction]]:
    """Keep first-seen patterns in order (deterministic, YAML order preserved)."""
    seen: set[tuple[Fraction, ...]] = set()
    out: list[list[Fraction]] = []
    for pat in patterns:
        key: tuple[Fraction, ...] = tuple(pat)
        if key not in seen:
            seen.add(key)
            out.append(pat)
    return out
