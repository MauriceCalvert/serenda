"""The notated-duration table and its lookups (population design S4b).

Values in whole notes: binary {2^-k}, dotted {3*2^-k}, and the triplet family
{1/(3*2^k), 2/(3*2^k), 4/(3*2^k)}, clipped to [1/64, 2]. **Double dots are
deliberately absent**: the corpus's apparent double-dotted eighths were gate-time
artefacts, and admitting them would let the recogniser "explain" a mis-read gate as
a real notated value -- the exact failure the IOI method exists to avoid.
"""
from __future__ import annotations

from fractions import Fraction

_MIN = Fraction(1, 64)
_MAX = Fraction(2, 1)
_MAX_POWER = 7                 # 2^-6 = 1/64 is the shortest admitted value


def _build_table() -> tuple[Fraction, ...]:
    values: set[Fraction] = set()
    for k in range(-1, _MAX_POWER):
        binary = Fraction(1, 2 ** k) if k >= 0 else Fraction(2, 1)
        values.add(binary)
        values.add(binary * 3 / 2)                       # dotted
        values.add(binary / 3)                           # triplet unit
        values.add(binary * 2 / 3)
        values.add(binary * 4 / 3)
    return tuple(sorted(v for v in values if _MIN <= v <= _MAX))


NOTATED = _build_table()
NOTATED_SET = frozenset(NOTATED)


def nearest_notated(value: Fraction) -> Fraction:
    """The notated value closest to ``value`` (ties resolve to the shorter)."""
    return min(NOTATED, key=lambda v: (abs(v - value), v))


def nearest_notated_capped(value: Fraction, *, cap: Fraction) -> Fraction | None:
    """The notated value closest to ``value`` among those <= cap; None if none fit."""
    admissible = [v for v in NOTATED if v <= cap]
    if not admissible:
        return None
    return min(admissible, key=lambda v: (abs(v - value), v))
