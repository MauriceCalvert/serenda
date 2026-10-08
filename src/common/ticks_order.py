"""Ordering for ``common.ticks.Ticks``: the four order comparisons, exact against an int or a
Rational, exact against a float the way ``Fraction._richcmp`` is (NaN and the infinities
compare as ``Fraction`` compares them), NotImplemented for anything else. Equality and the
hash are the class's own, since Python pairs them per class.
"""
from __future__ import annotations

import operator
from fractions import Fraction
from typing import Callable

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks_identity import operand_ticks

_Order = Callable[[object, object], bool]


class TicksOrder:
    """Mixin: ``<``, ``<=``, ``>``, ``>=`` in terms of ``_ticks``; the class supplies the slot."""
    __slots__ = ()
    _ticks: int

    def _compare(self, other: object, op: _Order) -> object:
        ticks = other._ticks if type(other) is type(self) else operand_ticks(other)
        if ticks is not None:
            return op(self._ticks, ticks)
        if type(other) is float:
            return op(Fraction(self._ticks, TICKS_PER_WHOLE), other)
        return NotImplemented

    def __lt__(self, other: object) -> object: return self._compare(other, operator.lt)
    def __le__(self, other: object) -> object: return self._compare(other, operator.le)
    def __gt__(self, other: object) -> object: return self._compare(other, operator.gt)
    def __ge__(self, other: object) -> object: return self._compare(other, operator.ge)
