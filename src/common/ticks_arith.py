"""Arithmetic for ``common.ticks.Ticks``: the mixed-operand and cold operators.

``Ticks`` itself carries only the hot same-type paths; everything that meets an int, a
Fraction or a float, and every operator a duration rarely needs (``**``, ``round(x, n)``,
``limit_denominator``, a format spec), lives here and answers exactly as ``Fraction`` does.

The unit rule shapes two results (L028): time divided by TIME is a dimensionless ratio and
comes back as a ``Fraction`` (``Ticks.__truediv__``); time divided by a NUMBER is time scaled
and stays ``Ticks``. ``//`` is an int and ``%`` a ``Ticks`` for either divisor, as for
``Fraction``. A result the grid cannot carry (``Ticks(1, 4) / 7``) is refused by ``ticks_of``.
"""
from __future__ import annotations

import operator
from fractions import Fraction
from typing import TYPE_CHECKING, Callable

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks_identity import fraction_str, operand_ticks, ticks_of

if TYPE_CHECKING:
    from common.ticks import Ticks

_Build = Callable[[int], "Ticks"]
_Exact = Callable[[int, int, _Build], object]
_Inexact = Callable[[float, float], object]


def _reversed(op: Callable[[float, float], object]) -> _Inexact:
    def apply(mine: float, other: float) -> object:
        return op(other, mine)
    return apply


def _add(a: int, b: int, build: _Build) -> Ticks: return build(a + b)
def _sub(a: int, b: int, build: _Build) -> Ticks: return build(a - b)
def _rsub(a: int, b: int, build: _Build) -> Ticks: return build(b - a)
def _mul(a: int, b: int, build: _Build) -> Ticks: return build(ticks_of(a * b, TICKS_PER_WHOLE * TICKS_PER_WHOLE))
def _div(a: int, b: int, build: _Build) -> Ticks: return build(ticks_of(a, b))
def _rdiv(a: int, b: int, build: _Build) -> Fraction: return Fraction(b, a)
def _floordiv(a: int, b: int, build: _Build) -> int: return a // b
def _rfloordiv(a: int, b: int, build: _Build) -> int: return b // a
def _mod(a: int, b: int, build: _Build) -> Ticks: return build(a % b)
def _rmod(a: int, b: int, build: _Build) -> Ticks: return build(b % a)
def _divmod(a: int, b: int, build: _Build) -> tuple[int, Ticks]: return a // b, build(a % b)
def _rdivmod(a: int, b: int, build: _Build) -> tuple[int, Ticks]: return b // a, build(b % a)


class TicksArith:
    """Mixin: every operator in terms of ``_ticks`` and ``_apply``; the class supplies the slot."""
    __slots__ = ()
    _ticks: int

    def _build(self, ticks: int) -> Ticks:
        out = object.__new__(type(self))
        out._ticks = ticks
        return out

    def _from_rational(self, value: object) -> object:
        """A Fraction result back onto the grid; an int or float result as it is."""
        return self._build(ticks_of(value.numerator, value.denominator)) if type(value) is Fraction else value

    def _apply(self, other: object, exact: _Exact, inexact: _Inexact) -> object:
        ticks = other._ticks if type(other) is type(self) else operand_ticks(other)
        if ticks is not None:
            return exact(self._ticks, ticks, self._build)
        if type(other) is float:
            return inexact(self._ticks / TICKS_PER_WHOLE, other)
        return NotImplemented

    def __add__(self, other: object) -> object: return self._apply(other, _add, operator.add)
    __radd__ = __add__
    def __sub__(self, other: object) -> object: return self._apply(other, _sub, operator.sub)
    def __rsub__(self, other: object) -> object: return self._apply(other, _rsub, _reversed(operator.sub))
    def __mul__(self, other: object) -> object: return self._apply(other, _mul, operator.mul)
    __rmul__ = __mul__
    def __truediv__(self, other: object) -> object: return self._apply(other, _div, operator.truediv)
    def __rtruediv__(self, other: object) -> object: return self._apply(other, _rdiv, _reversed(operator.truediv))
    def __floordiv__(self, other: object) -> object: return self._apply(other, _floordiv, operator.floordiv)
    def __rfloordiv__(self, other: object) -> object: return self._apply(other, _rfloordiv, _reversed(operator.floordiv))
    def __mod__(self, other: object) -> object: return self._apply(other, _mod, operator.mod)
    def __rmod__(self, other: object) -> object: return self._apply(other, _rmod, _reversed(operator.mod))
    def __divmod__(self, other: object) -> object: return self._apply(other, _divmod, divmod)
    def __rdivmod__(self, other: object) -> object: return self._apply(other, _rdivmod, _reversed(divmod))

    def __pow__(self, other: object, modulo: object = None) -> object:
        assert modulo is None, "pow(Ticks, n, modulo) is not defined, as for Fraction"
        return self._from_rational(Fraction(self._ticks, TICKS_PER_WHOLE) ** other)  # type: ignore[operator]

    def __rpow__(self, other: object) -> object:
        return self._from_rational(other ** Fraction(self._ticks, TICKS_PER_WHOLE))  # type: ignore[operator]

    def __round__(self, ndigits: int | None = None) -> object:
        if ndigits is not None:
            return self._from_rational(round(Fraction(self._ticks, TICKS_PER_WHOLE), ndigits))
        floor, remainder = divmod(self._ticks, TICKS_PER_WHOLE)
        if remainder * 2 != TICKS_PER_WHOLE:
            return floor + (remainder * 2 > TICKS_PER_WHOLE)
        return floor + floor % 2  # lawcheck: L028 round-half-to-even parity, Fraction.__round__'s own rule, not a clock

    def limit_denominator(self, max_denominator: int = 10**6) -> Ticks:
        return self._from_rational(Fraction(self._ticks, TICKS_PER_WHOLE).limit_denominator(max_denominator))  # type: ignore[return-value]

    def __format__(self, format_spec: str) -> str:
        return fraction_str(self._ticks) if format_spec == "" else format(Fraction(self._ticks, TICKS_PER_WHOLE), format_spec)
