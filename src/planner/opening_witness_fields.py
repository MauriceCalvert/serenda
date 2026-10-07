"""The scalar fields of the free opening's witness rows (docs/Tier3_Design/toccata.md S6d.2): a metre, a bar span, a
share, a list of counts -- each validated, refused naming the row and the key. Split out of
`planner.opening_witness_rows` at the M008 gate.
"""
from __future__ import annotations

from fractions import Fraction

from common.artefact_gates import count, number


def parse_metre(raw: object, *, source: str) -> tuple[int, int]:
    assert isinstance(raw, str) and raw.count("/") == 1, f"{source}: metre must read 'num/den', got {raw!r}"
    num, den = raw.split("/")
    assert num.isdigit() and den.isdigit() and int(num) > 0 and int(den) > 0, f"{source}: metre {raw!r} is no metre"
    return int(num), int(den)


def parse_bars(raw: object, *, source: str) -> int:
    assert isinstance(raw, list) and len(raw) == 2 and all(type(b) is int for b in raw) and 1 <= raw[0] <= raw[1], (
        f"{source}: bars must be [first, last] 1-based with first <= last, got {raw!r}")
    return raw[1] - raw[0] + 1


def parse_share(raw: object, *, source: str) -> float:
    value: float = number(raw=raw, source=source)
    assert 0.0 <= value <= 1.0, f"{source}: a share in [0, 1], got {value}"
    return value


def parse_value(raw: object, *, source: str) -> Fraction:
    """A note value written 'n/d' (a whole note is '1/1'), refused unless it is a power-of-two fraction of a whole."""
    assert isinstance(raw, str) and raw.count("/") == 1 and all(x.isdigit() for x in raw.split("/")), (
        f"{source}: a note value reads 'n/d', got {raw!r}")
    value: Fraction = Fraction(raw)
    assert value.numerator == 1 and value.denominator & (value.denominator - 1) == 0, (
        f"{source}: {raw!r} is no note value (1/1, 1/2, 1/4, ...)")
    return value


def parse_counts(raw: object, *, source: str) -> tuple[int, ...]:
    assert isinstance(raw, list), f"{source}: expected a list of counts, got {raw!r}"
    return tuple(count(raw=v, source=f"{source}[{i}]") for i, v in enumerate(raw))
