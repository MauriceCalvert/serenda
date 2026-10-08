"""Arithmetic for ``common.ticks.Ticks``: the mixed-operand and cold operators.

``Ticks`` itself carries only the hot same-type paths; everything that meets an int, a
Fraction or a float, and every operator a duration rarely needs (``**``, ``round(x, n)``,
``limit_denominator``, a format spec), lives here and answers exactly as ``Fraction`` does.

THE RULE: arithmetic never refuses. Every result is the exact value the two Fractions would
give; it comes back as a ``Ticks`` when it sits on the grid and as that ``Fraction`` when it does
not (a seventh of a span, a quarter times a seventh). Only CONSTRUCTING a time value from an
off-grid number is refused (``ticks_of``: ``Ticks(1, 7)``, a Note's onset), because that is
where a time leaves the grid for good; an intermediate measure may leave it and come back.

The unit rule shapes division (L028, ``Ticks.__truediv__``, which the class owns entire): time
over an int COUNT is time (``duration / 2``: a Ticks, or the exact Fraction when the count does
not divide it); time over a Ticks, a Fraction or any other Rational is a dimensionless ratio
and is always a ``Fraction``, since a Fraction divisor cannot say whether it is a bar length or
a share. A number over time is a ``Fraction`` (``_rdiv``). ``//`` is an int and ``%`` a ``Ticks``
for either divisor, as for ``Fraction``.
"""
from __future__ import annotations

import operator
from fractions import Fraction
from numbers import Rational
from typing import TYPE_CHECKING, Callable

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks_identity import fraction_str, operand_ticks

if TYPE_CHECKING:
    from common.ticks import Ticks

_Build = Callable[[int], "Ticks"]
_Exact = Callable[[int, int, _Build], object]
_Inexact = Callable[[object, object], object]
_GRID_SQUARED: int = TICKS_PER_WHOLE * TICKS_PER_WHOLE


def _reversed(op: Callable[[object, object], object]) -> _Inexact:
    def apply(mine: object, other: object) -> object:
        return op(other, mine)
    return apply


def _add(a: int, b: int, build: _Build) -> Ticks: return build(a + b)
def _sub(a: int, b: int, build: _Build) -> Ticks: return build(a - b)
def _rsub(a: int, b: int, build: _Build) -> Ticks: return build(b - a)
def _rdiv(a: int, b: int, build: _Build) -> Fraction: return Fraction(b, a)
def _floordiv(a: int, b: int, build: _Build) -> int: return a // b
def _rfloordiv(a: int, b: int, build: _Build) -> int: return b // a
def _mod(a: int, b: int, build: _Build) -> Ticks: return build(a % b)
def _rmod(a: int, b: int, build: _Build) -> Ticks: return build(b % a)
def _divmod(a: int, b: int, build: _Build) -> tuple[int, Ticks]: return a // b, build(a % b)
def _rdivmod(a: int, b: int, build: _Build) -> tuple[int, Ticks]: return b // a, build(b % a)


def _mul(a: int, b: int, build: _Build) -> Ticks | Fraction:
    """(a/W) * (b/W): on the grid when W divides a*b, else the exact Fraction."""
    quotient, remainder = divmod(a * b, TICKS_PER_WHOLE)
    return build(quotient) if remainder == 0 else Fraction(a * b, _GRID_SQUARED)


class TicksArith:
    """Mixin: every operator in terms of ``ticks`` and ``_apply``; the class supplies the slot."""
    __slots__ = ()
    ticks: int

    def _build(self, ticks: int) -> Ticks:
        out = object.__new__(type(self))
        out.ticks = ticks
        return out

    def _fold(self, value: object) -> object:
        """A Fraction result back onto the grid when it fits, itself when it does not; a tuple
        member by member; an int or float as it is."""
        if type(value) is tuple:
            return tuple(self._fold(part) for part in value)
        if type(value) is not Fraction:
            return value
        ticks = operand_ticks(value)
        return value if ticks is None else self._build(ticks)

    def _apply(self, other: object, exact: _Exact, inexact: _Inexact) -> object:
        ticks = other.ticks if type(other) is type(self) else operand_ticks(other)
        if ticks is not None:
            return exact(self.ticks, ticks, self._build)
        if type(other) is float:
            return inexact(self.ticks / TICKS_PER_WHOLE, other)
        if isinstance(other, Rational):      # off the grid: the two Fractions' own answer, folded
            return self._fold(inexact(Fraction(self.ticks, TICKS_PER_WHOLE), other))
        return NotImplemented

    def __add__(self, other: object) -> object: return self._apply(other, _add, operator.add)
    __radd__ = __add__
    def __sub__(self, other: object) -> object: return self._apply(other, _sub, operator.sub)
    def __rsub__(self, other: object) -> object: return self._apply(other, _rsub, _reversed(operator.sub))
    def __mul__(self, other: object) -> object: return self._apply(other, _mul, operator.mul)
    __rmul__ = __mul__
    def __rtruediv__(self, other: object) -> object: return self._apply(other, _rdiv, _reversed(operator.truediv))
    def __floordiv__(self, other: object) -> object: return self._apply(other, _floordiv, operator.floordiv)
    def __rfloordiv__(self, other: object) -> object: return self._apply(other, _rfloordiv, _reversed(operator.floordiv))
    def __mod__(self, other: object) -> object: return self._apply(other, _mod, operator.mod)
    def __rmod__(self, other: object) -> object: return self._apply(other, _rmod, _reversed(operator.mod))
    def __divmod__(self, other: object) -> object: return self._apply(other, _divmod, divmod)
    def __rdivmod__(self, other: object) -> object: return self._apply(other, _rdivmod, _reversed(divmod))

    def __pow__(self, other: object, modulo: object = None) -> object:
        assert modulo is None, "pow(Ticks, n, modulo) is not defined, as for Fraction"
        return self._fold(Fraction(self.ticks, TICKS_PER_WHOLE) ** other)  # type: ignore[operator]

    def __rpow__(self, other: object) -> object:
        return self._fold(other ** Fraction(self.ticks, TICKS_PER_WHOLE))  # type: ignore[operator]

    def __round__(self, ndigits: int | None = None) -> object:
        if ndigits is not None:
            return self._fold(round(Fraction(self.ticks, TICKS_PER_WHOLE), ndigits))
        floor, remainder = divmod(self.ticks, TICKS_PER_WHOLE)
        if remainder * 2 != TICKS_PER_WHOLE:
            return floor + (remainder * 2 > TICKS_PER_WHOLE)
        return floor + floor % 2  # lawcheck: L028 round-half-to-even parity, Fraction.__round__'s own rule, not a clock

    def limit_denominator(self, max_denominator: int = 10**6) -> object:
        return self._fold(Fraction(self.ticks, TICKS_PER_WHOLE).limit_denominator(max_denominator))

    def __format__(self, format_spec: str) -> str:
        return fraction_str(self.ticks) if format_spec == "" else format(Fraction(self.ticks, TICKS_PER_WHOLE), format_spec)
