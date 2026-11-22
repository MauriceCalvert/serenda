"""Bind exact scalar dimensions without deriving time from note counts."""
from fractions import Fraction as F
from typing import Callable, Mapping

from .tree_values import exact, require

Numeric = int | F
Resolved = tuple[str, object]
TimeLookup = Callable[[Mapping], F]


def quantity(expr: object, env: Mapping, kinds: Mapping, bar: F, address: str,
             expected: str = "", lookup: TimeLookup | None = None) -> Resolved:
    if not isinstance(expr, Mapping):
        if expected in ("time", "ratio"):
            return expected, exact(expr)
        if expected in ("bar_count", "count", "semitones", "degrees"):
            require(type(expr) is int, address, f"{expected} needs an integer")
            return expected, expr
        if isinstance(expr, str) and "/" in expr:
            return "time", exact(expr)
        return expected or "literal", expr
    require(len(expr) == 1, address, "expected one scalar expression")
    op, arg = next(iter(expr.items()))
    if op == "var":
        require(arg in env, address, f"unknown variable {arg}")
        kind = kinds.get(arg, {"home": "key_area", "tempo": "tempo", "metre": "metre"}.get(arg))
        require(not expected or expected == kind, address, f"{arg} has type {kind}, expected {expected}")
        return kind, env[arg]
    if op == "ref":
        require(lookup is not None, address, "timing reference is unavailable at this boundary")
        require(not expected or expected == "time", address, f"expected {expected}, got time")
        return "time", lookup(arg)
    if op == "bars":
        require(not expected or expected == "time", address, f"expected {expected}, got time")
        _, count = quantity(arg, env, kinds, bar, address, "bar_count", lookup)
        require(count >= 0, address, "negative bar count")
        return "time", count * bar  # lawcheck: L028 Authored bar count times metre.
    return arithmetic(op, arg, env, kinds, bar, address, expected, lookup)


def arithmetic(op: str, arg: object, env: Mapping, kinds: Mapping, bar: F, address: str,
               expected: str, lookup: TimeLookup | None) -> Resolved:
    require(op in ("add", "sub", "mul") and isinstance(arg, tuple) and len(arg) == 2, address,
            f"invalid scalar expression {op}")
    left, right = arg
    if op == "mul":
        return multiplied(left, right, env, kinds, bar, address, expected, lookup)
    a_kind, a = quantity(left, env, kinds, bar, address, expected, lookup)
    b_kind, b = quantity(right, env, kinds, bar, address, a_kind, lookup)
    require(a_kind == b_kind and type(a) in (F, int) and type(b) in (F, int),
            address, f"{op} requires two numeric values of the same type")
    return a_kind, a + b if op == "add" else a - b


def multiplied(left: object, right: object, env: Mapping, kinds: Mapping, bar: F,
               address: str, expected: str, lookup: TimeLookup | None) -> Resolved:
    """One explicit ratio (or a literal multiplier) scales one numeric quantity."""
    values = (left, right)
    ratio_indices = [index for index, value in enumerate(values) if isinstance(value, Mapping)
                     and set(value) == {"var"} and kinds.get(value["var"]) == "ratio"]
    if not ratio_indices:
        ratio_indices = [index for index, value in enumerate(values) if type(value) in (int, str)]
    require(len(ratio_indices) == 1, address, "mul needs one identifiable dimensionless ratio")
    ratio_index = ratio_indices[0]
    _, ratio = quantity(values[ratio_index], env, kinds, bar, address, "ratio", lookup)
    kind, number = quantity(values[1 - ratio_index], env, kinds, bar, address, expected, lookup)
    require(kind in ("time", "bar_count", "count", "semitones", "degrees") and type(number) in (F, int),
            address, "mul needs a typed quantity")
    value = ratio * number
    if kind != "time":
        require(value.denominator == 1, address, f"{kind} must remain integral")
        return kind, value.numerator
    return kind, value
