"""``Ticks``: a whole-note-unit time value as an integer tick count, bit-identical to ``Fraction``.

Replaces ``fractions.Fraction`` for durations, onsets and offsets (the convention
``Fraction(1, 4)`` = crotchet, ``common.domain``). A ``Ticks`` holds ONE int, its count on the
``constants_ticks`` grid (3840 per whole note), so addition, comparison and hashing are integer
operations with no gcd, no normalisation and no modular inverse per value; ``Fraction`` pays
all three on every operation.

Interchangeable with ``Fraction`` wherever one meets the other: equal values are ``==`` and hash
alike in either direction, so a ``Ticks`` finds the ``Fraction`` key in a dict and collapses
with it in a set; mixed arithmetic answers what the two Fractions would (``Fraction`` yields to
us for an operand it does not know, and we read a Rational through its ratio). ``str`` and
``float`` are those of the equal ``Fraction``; ``repr`` is honest (``Ticks(3, 8)``).
``tests/ticks_identity_test.py`` pins every one of these against ``Fraction`` itself.

Constructed as a Fraction is: ``Ticks(n)``, ``Ticks(n, d)``, ``Ticks('3/8')``, ``Ticks(0.375)``,
``Ticks(fraction)``; from a raw tick count with ``of_ticks``. A value OFF the grid is refused
at construction (``ticks_identity.ticks_of``), never rounded.

Immutable: ``_ticks`` is the one slot, read through ``.ticks``; there is no ``__dict__``.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd
from numbers import Rational

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks_arith import TicksArith
from common.ticks_identity import fraction_hash, fraction_str, parse_ticks, ticks_of
from common.ticks_order import TicksOrder


class Ticks(TicksArith, TicksOrder):
    __slots__ = ("_ticks",)

    def __new__(cls, numerator: object = 0, denominator: object = None) -> Ticks:
        if denominator is None and type(numerator) is int:
            return of_ticks(numerator * TICKS_PER_WHOLE)
        if denominator is None:
            return numerator if type(numerator) is Ticks else of_ticks(parse_ticks(numerator))
        if type(numerator) is int and type(denominator) is int:
            return of_ticks(ticks_of(numerator, denominator))
        return of_ticks(parse_ticks(Fraction(numerator, denominator)))  # type: ignore[arg-type]

    @property
    def ticks(self) -> int: return self._ticks

    def as_integer_ratio(self) -> tuple[int, int]:
        divisor = gcd(self._ticks, TICKS_PER_WHOLE)
        return self._ticks // divisor, TICKS_PER_WHOLE // divisor

    @property
    def numerator(self) -> int: return self.as_integer_ratio()[0]

    @property
    def denominator(self) -> int: return self.as_integer_ratio()[1]

    # Hot paths: a same-type operand is one int operation; anything else goes to the mixin.
    def __add__(self, other: object) -> object:
        return of_ticks(self._ticks + other._ticks) if type(other) is Ticks else TicksArith.__add__(self, other)

    def __sub__(self, other: object) -> object:
        return of_ticks(self._ticks - other._ticks) if type(other) is Ticks else TicksArith.__sub__(self, other)

    def __mul__(self, other: object) -> object:
        return of_ticks(self._ticks * other) if type(other) is int else TicksArith.__mul__(self, other)

    def __truediv__(self, other: object) -> object:
        return Fraction(self._ticks, other._ticks) if type(other) is Ticks else TicksArith.__truediv__(self, other)

    def __eq__(self, other: object) -> object:
        return self._ticks == other._ticks if type(other) is Ticks else TicksOrder._compare(self, other, _eq)

    def __hash__(self) -> int: return fraction_hash(self._ticks)
    def __bool__(self) -> bool: return self._ticks != 0
    def __neg__(self) -> Ticks: return of_ticks(-self._ticks)
    def __pos__(self) -> Ticks: return self
    def __abs__(self) -> Ticks: return of_ticks(abs(self._ticks))
    def __float__(self) -> float: return self._ticks / TICKS_PER_WHOLE
    def __floor__(self) -> int: return self._ticks // TICKS_PER_WHOLE
    def __ceil__(self) -> int: return -(-self._ticks // TICKS_PER_WHOLE)
    def __trunc__(self) -> int: return -(-self._ticks // TICKS_PER_WHOLE) if self._ticks < 0 else self._ticks // TICKS_PER_WHOLE
    __int__ = __trunc__
    def __str__(self) -> str: return fraction_str(self._ticks)
    def __repr__(self) -> str: return "Ticks(%d, %d)" % self.as_integer_ratio()
    def __reduce__(self) -> tuple[object, tuple[int]]: return of_ticks, (self._ticks,)
    def __copy__(self) -> Ticks: return self
    def __deepcopy__(self, memo: object) -> Ticks: return self


def _eq(a: object, b: object) -> bool: return a == b


def of_ticks(ticks: int) -> Ticks:
    """The ``Ticks`` holding a raw tick count: the fast constructor every operator uses."""
    out = object.__new__(Ticks)
    out._ticks = ticks
    return out


Rational.register(Ticks)
