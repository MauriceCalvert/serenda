"""The identities that make a ``Ticks`` indistinguishable from the equal ``Fraction``.

Pure functions over an integer tick count on the ``constants_ticks`` grid. ``fraction_hash``
and ``fraction_str`` reproduce ``hash(Fraction(ticks, TICKS_PER_WHOLE))`` and
``str(Fraction(ticks, TICKS_PER_WHOLE))`` without building the Fraction; ``ticks_of`` is the
one conversion INTO the grid, and the one place a value off the grid is refused.
"""
from fractions import Fraction
from functools import lru_cache
from math import gcd
from numbers import Rational

from common.constants_ticks import (
    HASH_MODULUS,
    HASH_RESERVED,
    HASH_SUBSTITUTE,
    TICKS_PER_WHOLE,
    TICKS_PER_WHOLE_INVERSE,
)

# The same memo CPython keeps on `fractions._hash_algorithm` (1 << 14 entries): the modular
# product is ~250 ns of bigint work, a hit ~65 ns, and a piece hashes few distinct values.
_HASH_MEMO: int = 1 << 14


@lru_cache(maxsize=_HASH_MEMO)
def fraction_hash(ticks: int) -> int:
    """``hash(Fraction(ticks, TICKS_PER_WHOLE))``, by the grid's modular inverse."""
    magnitude: int = (abs(ticks) * TICKS_PER_WHOLE_INVERSE) % HASH_MODULUS
    result: int = magnitude if ticks >= 0 else -magnitude
    return HASH_SUBSTITUTE if result == HASH_RESERVED else result


def fraction_str(ticks: int) -> str:
    """``str(Fraction(ticks, TICKS_PER_WHOLE))``: lowest terms, ``n`` or ``n/d``."""
    divisor: int = gcd(ticks, TICKS_PER_WHOLE)
    numerator: int = ticks // divisor
    denominator: int = TICKS_PER_WHOLE // divisor
    return str(numerator) if denominator == 1 else f"{numerator}/{denominator}"


def ticks_of(numerator: int, denominator: int) -> int:
    """The tick count of ``numerator/denominator`` whole notes; REFUSES a value off the grid.

    A zero denominator raises ZeroDivisionError, as ``Fraction(n, 0)`` does.
    """
    quotient, remainder = divmod(numerator * TICKS_PER_WHOLE, denominator)
    assert remainder == 0, (
        f"{numerator}/{denominator} whole notes is off the {TICKS_PER_WHOLE}-tick grid "
        f"(it needs a denominator dividing {TICKS_PER_WHOLE}); a duration the grid cannot "
        "carry is a bug at its source, not a value to round"
    )
    return quotient


def fraction_ticks(other: object) -> int | None:
    """The ticks of an exact ``Fraction`` ON the grid, else None: the arithmetic's hot path for a Fraction operand
    (a planner's Fraction rhythm meeting a Ticks onset), with no ABC check; everything else goes the general way."""
    if type(other) is not Fraction:
        return None
    ticks, off = divmod(other.numerator * TICKS_PER_WHOLE, other.denominator)
    return None if off else ticks


def operand_ticks(other: object) -> int | None:
    """The ticks of an int or an ON-GRID Rational operand, else None: an off-grid Rational (a ratio,
    a seventh of a span) is computed in Fraction by the caller, never refused; a float is inexact;
    anything else is foreign, and the operator returns NotImplemented for it."""
    if type(other) is int:
        return other * TICKS_PER_WHOLE
    if type(other) is Fraction or isinstance(other, Rational):     # the exact type first: no ABC check
        quotient, remainder = divmod(other.numerator * TICKS_PER_WHOLE, other.denominator)
        return quotient if remainder == 0 else None
    return None


def parse_ticks(value: object) -> int:
    """The ticks of anything ``Fraction`` itself constructs from (a str such as ``'3/8'`` or
    ``'0.375'``, a float, a Decimal, a Rational), on the grid or refused."""
    exact: Fraction = Fraction(value)  # type: ignore[arg-type]  # Fraction refuses garbage itself
    return ticks_of(exact.numerator, exact.denominator)
