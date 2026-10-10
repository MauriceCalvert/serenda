"""Ordering for ``common.ticks.Ticks``: the four order comparisons, exact against an int or a
Rational, exact against a float the way ``Fraction._richcmp`` is (NaN and the infinities
compare as ``Fraction`` compares them), NotImplemented for anything else. Equality and the
hash are the class's own, since Python pairs them per class.
"""
from __future__ import annotations

import operator
from fractions import Fraction
from numbers import Rational
from typing import Callable

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks_identity import operand_ticks

_Order = Callable[[object, object], bool]


class TicksOrder:
    """Mixin: ``<``, ``<=``, ``>``, ``>=`` in terms of ``ticks``; the class supplies the slot."""
    __slots__ = ()
    ticks: int

    def _compare(self, other: object, op: _Order) -> object:
        ticks = other.ticks if type(other) is type(self) else operand_ticks(other)
        if ticks is not None:
            return op(self.ticks, ticks)
        if type(other) is float or isinstance(other, Rational):   # inexact, or a Rational off the grid
            return op(Fraction(self.ticks, TICKS_PER_WHOLE), other)
        return NotImplemented

    # Hot paths: a same-type operand compares its ints in place; anything else goes through `_compare`.
    def __lt__(self, other: object) -> object:
        return self.ticks < other.ticks if type(other) is type(self) else self._compare(other, operator.lt)

    def __le__(self, other: object) -> object:
        return self.ticks <= other.ticks if type(other) is type(self) else self._compare(other, operator.le)

    def __gt__(self, other: object) -> object:
        return self.ticks > other.ticks if type(other) is type(self) else self._compare(other, operator.gt)

    def __ge__(self, other: object) -> object:
        return self.ticks >= other.ticks if type(other) is type(self) else self._compare(other, operator.ge)
