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

``ticks`` is the one slot, PUBLIC and read raw by the hot loops (the checker's timeline walk,
the weave's walks: *"compare and add the raw .ticks ints rather than Ticks objects"*, operator
2026-10-08) -- an int attribute read, not a property call. There is no ``__dict__``; the value
is immutable by contract, as a Fraction's ``_numerator`` is, and nothing writes it after
``of_ticks``.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd
from numbers import Rational
from operator import attrgetter

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks_arith import TicksArith
from common.ticks_identity import fraction_hash, fraction_str, fraction_ticks, operand_ticks, parse_ticks, ticks_of
from common.ticks_order import TicksOrder


class Ticks(TicksArith, TicksOrder):
    __slots__ = ("ticks",)
    ticks: int

    def __new__(cls, numerator: object = 0, denominator: object = None) -> Ticks:
        if denominator is None and type(numerator) is int:
            return of_ticks(numerator * TICKS_PER_WHOLE)
        if denominator is None and type(numerator) is Ticks:
            return numerator
        if denominator is None and type(numerator) is Fraction:
            return of_ticks(ticks_of(numerator.numerator, numerator.denominator))
        if denominator is None:
            return of_ticks(parse_ticks(numerator))
        if type(numerator) is int and type(denominator) is int:
            return of_ticks(ticks_of(numerator, denominator))
        return of_ticks(parse_ticks(Fraction(numerator, denominator)))  # type: ignore[arg-type]

    def as_integer_ratio(self) -> tuple[int, int]:
        divisor = gcd(self.ticks, TICKS_PER_WHOLE)
        return self.ticks // divisor, TICKS_PER_WHOLE // divisor

    @property
    def numerator(self) -> int: return self.as_integer_ratio()[0]

    @property
    def denominator(self) -> int: return self.as_integer_ratio()[1]

    # Hot paths: a same-type operand is one int operation, an on-grid Fraction one divmod more (a planner's
    # Fraction rhythm meeting a Ticks onset); anything else goes to the mixin.
    def __add__(self, other: object) -> object:
        ticks = other.ticks if type(other) is Ticks else fraction_ticks(other)
        return TicksArith.__add__(self, other) if ticks is None else of_ticks(self.ticks + ticks)

    __radd__ = __add__

    def __sub__(self, other: object) -> object:
        ticks = other.ticks if type(other) is Ticks else fraction_ticks(other)
        return TicksArith.__sub__(self, other) if ticks is None else of_ticks(self.ticks - ticks)

    def __rsub__(self, other: object) -> object:
        ticks = fraction_ticks(other)
        return TicksArith.__rsub__(self, other) if ticks is None else of_ticks(ticks - self.ticks)

    def __mul__(self, other: object) -> object:
        return of_ticks(self.ticks * other) if type(other) is int else TicksArith.__mul__(self, other)

    __rmul__ = __mul__          # `3 * beat` reaches the same int fast path as `beat * 3`

    def __truediv__(self, other: object) -> object:
        """Time over an int COUNT is time: ``duration / 2`` is a Ticks, and a count that does not
        divide it gives the exact Fraction (a seventh of a span). Time over anything else -- a Ticks,
        a Fraction, any Rational -- is a dimensionless ratio and is the ``Fraction`` the two Fractions
        would give (L028); over a float, a float. Never refused (``ticks_arith``)."""
        if type(other) is int:
            quotient, remainder = divmod(self.ticks, other)
            return of_ticks(quotient) if remainder == 0 else Fraction(self.ticks, other * TICKS_PER_WHOLE)
        if type(other) is float:
            return self.ticks / TICKS_PER_WHOLE / other
        return Fraction(self.ticks, TICKS_PER_WHOLE) / other  # type: ignore[operator]

    def __eq__(self, other: object) -> object:
        return self.ticks == other.ticks if type(other) is Ticks else TicksOrder._compare(self, other, _eq)

    def __hash__(self) -> int: return fraction_hash(self.ticks)
    def __bool__(self) -> bool: return self.ticks != 0
    def __neg__(self) -> Ticks: return of_ticks(-self.ticks)
    def __pos__(self) -> Ticks: return self
    def __abs__(self) -> Ticks: return of_ticks(abs(self.ticks))
    def __float__(self) -> float: return self.ticks / TICKS_PER_WHOLE
    def __floor__(self) -> int: return self.ticks // TICKS_PER_WHOLE
    def __ceil__(self) -> int: return -(-self.ticks // TICKS_PER_WHOLE)
    def __trunc__(self) -> int: return -(-self.ticks // TICKS_PER_WHOLE) if self.ticks < 0 else self.ticks // TICKS_PER_WHOLE
    __int__ = __trunc__
    def __str__(self) -> str: return fraction_str(self.ticks)
    def __repr__(self) -> str: return "Ticks(%d, %d)" % self.as_integer_ratio()
    def __reduce__(self) -> tuple[object, tuple[int]]: return of_ticks, (self.ticks,)
    def __copy__(self) -> Ticks: return self
    def __deepcopy__(self, memo: object) -> Ticks: return self


def _eq(a: object, b: object) -> bool: return a == b


def of_ticks(ticks: int) -> Ticks:
    """The ``Ticks`` holding a raw tick count: the fast constructor every operator uses."""
    out = object.__new__(Ticks)
    out.ticks = ticks
    return out


def time_ticks(value: object) -> int:
    """The raw ticks of a time value however it is still carried: a ``Ticks`` read raw, an int or
    an on-grid Rational (a Fraction a not-yet-migrated producer built) landed on the grid, an
    off-grid one refused with ``ticks_of``'s message. The one seam a hot loop reads a position
    through until every producer hands it a ``Ticks``."""
    if type(value) is Ticks:
        return value.ticks
    ticks = operand_ticks(value)
    assert ticks is not None or isinstance(value, Rational), f"{value!r} is not a time value (a Ticks, an int or a Rational)"
    return ticks if ticks is not None else ticks_of(value.numerator, value.denominator)  # type: ignore[attr-defined]


# The sort key for a list of Ticks: ints compared in C, not Ticks objects in Python.
TICKS_KEY = attrgetter("ticks")

Rational.register(Ticks)
