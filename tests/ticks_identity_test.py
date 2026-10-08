"""``common.ticks.Ticks`` is bit-identical to ``fractions.Fraction`` on the tick grid.

Every fixture builds its expectation from ``Fraction`` ITSELF, never from a hand-written
value: the contract is "whatever Fraction answers", pinned over the whole grid vocabulary
(every denominator dividing TICKS_PER_WHOLE) and a seeded random sweep of the integer range.

The contract, operator by operator:
  * ``==``, ``hash``, ``str``, ``float``, ``int``, ``floor``, ``ceil``, ``trunc``, ``round``,
    ``bool``, ``abs``, ``-``, ``+``, ``numerator``, ``denominator``, ``as_integer_ratio``,
    ``limit_denominator``, ``format``: the Fraction's answer, to the bit.
  * ``+ - * // % divmod **`` and the six comparisons against a Ticks, a Fraction, an int or a
    float, on EITHER side: the answer the two Fractions give; a Fraction-valued answer comes
    back as a ``Ticks`` when it sits on the grid and as that ``Fraction`` when it does not.
    Arithmetic never refuses.
  * ``/``: time / int count is time (a Ticks, or the exact Fraction when the count does not
    divide it); time / Ticks and time / Fraction are a dimensionless ratio and always a
    ``Fraction``; number / time is a ``Fraction``.
  * a zero divisor raises ZeroDivisionError, as for Fraction; a value off the grid at
    CONSTRUCTION is an AssertionError, a garbage string a ValueError (Fraction's own).

The falsifiable half (E007): the refusal fixtures at the end are inputs the type MUST reject.
"""
from __future__ import annotations

import copy
import math
import operator
import pickle
import random
from fractions import Fraction
from typing import Callable

import pytest

from common.constants_ticks import TICKS_PER_WHOLE
from common.ticks import Ticks, of_ticks
from common.ticks_identity import fraction_hash, fraction_str, ticks_of

_DIVISORS: list[int] = [d for d in range(1, TICKS_PER_WHOLE + 1) if TICKS_PER_WHOLE % d == 0]
_GRID: list[Fraction] = sorted({Fraction(n, d) for d in _DIVISORS for n in range(-9, 10)}
                               | {Fraction(k) for k in (-1000, -17, 100, 12345, 10**9)})
_CORE: list[Fraction] = [Fraction(n, d) for d in (1, 2, 3, 4, 8, 12, 16, 32, 48, 96, 192, 3840)
                         for n in (-5, -1, 0, 1, 2, 3, 7)]
_FLOATS: list[float] = [0.0, 0.25, -0.375, 0.1, 1.0, 2.5, 1e-9, 1e300, math.inf, -math.inf, math.nan]
_SPECS: list[str] = ["", ">8", "<8", "^9", ".3f", "10.2f", "e", "%", "+.1%", "g"]


def _grid_sample(seed: int, count: int) -> list[Fraction]:
    rng = random.Random(seed)
    return [rng.choice(_GRID) for _ in range(count)]


def _ticks_or_refusal(fn: Callable[[], object]) -> object:
    """What a grid-valued Ticks operation answers, or the AssertionError that refuses it."""
    try:  # test code is exempt from L001; the refusal is the measured outcome here
        return fn()
    except AssertionError:
        return AssertionError


def _expect(value: object) -> object:
    """The Fraction-side answer, folded onto the Ticks contract: a Fraction on the grid IS a
    Ticks; a Fraction off the grid stays that Fraction (never a refusal); anything else is itself."""
    if type(value) is Fraction:
        return Ticks(value) if (value.numerator * TICKS_PER_WHOLE) % value.denominator == 0 else value
    if type(value) is tuple:
        return tuple(_expect(part) for part in value)
    return value


def _same(actual: object, expected: object) -> bool:
    """Bit-identity: same type, same value (a NaN float equals a NaN float here)."""
    if type(actual) is not type(expected):
        return False
    if type(actual) is tuple:
        return all(_same(a, e) for a, e in zip(actual, expected, strict=True))
    if type(actual) is float and math.isnan(actual):
        return math.isnan(expected)  # type: ignore[arg-type]
    if type(actual) is Ticks:
        return actual.ticks == expected.ticks  # type: ignore[attr-defined]
    return actual == expected


_BINARY: dict[str, Callable[[object, object], object]] = {
    "add": operator.add, "sub": operator.sub, "mul": operator.mul, "truediv": operator.truediv,
    "floordiv": operator.floordiv, "mod": operator.mod, "divmod": divmod,
    "eq": operator.eq, "ne": operator.ne, "lt": operator.lt, "le": operator.le,
    "gt": operator.gt, "ge": operator.ge,
}


def _fraction_answer(op: Callable[[object, object], object], a: object, b: object) -> object:
    try:  # a zero divisor on the Fraction side is the expected outcome, not a test failure
        return op(a, b)
    except ZeroDivisionError:
        return ZeroDivisionError


def _ticks_answer(op: Callable[[object, object], object], a: object, b: object) -> object:
    try:
        return _ticks_or_refusal(lambda: op(a, b))
    except ZeroDivisionError:
        return ZeroDivisionError


def _check_pair(name: str, a: Fraction, b: Fraction, left: object, right: object) -> None:
    """``left op right`` (Ticks/Fraction/int operands) answers what ``a op b`` (Fractions) does."""
    op = _BINARY[name]
    expected = _expect(_fraction_answer(op, a, b))
    if name == "truediv" and type(right) is not int and expected is not ZeroDivisionError:
        expected = Fraction(a / b)                       # a ratio unless the divisor is an int COUNT
    actual = _ticks_answer(op, left, right)
    assert _same(actual, expected), f"{left!r} {name} {right!r}: got {actual!r}, Fraction says {expected!r}"


def _operand_forms(value: Fraction) -> list[object]:
    forms: list[object] = [Ticks(value), value]
    if value.denominator == 1:
        forms.append(int(value))
    return forms


class CheckTicksConstruction:
    @pytest.mark.parametrize("value", _GRID)
    def check_every_constructor_form_lands_on_the_fraction(self, value: Fraction) -> None:
        expected = Ticks(value.numerator, value.denominator)
        assert Ticks(value) is not None and _same(Ticks(value), expected)
        assert _same(Ticks(str(value)), expected)
        if Fraction(float(value)) == value:                # an inexact float is refused (CheckTicksRefusals)
            assert _same(Ticks(float(value)), expected)
        assert _same(Ticks(Fraction(value.numerator * 7, value.denominator * 7)), expected)
        assert _same(Ticks(value * 3, 3), expected)
        if value.denominator == 1:
            assert _same(Ticks(int(value)), expected)
        assert Ticks(expected) is expected
        assert _same(of_ticks(expected.ticks), expected)

    def check_decimal_string_and_negative_denominator(self) -> None:
        assert _same(Ticks("0.375"), Ticks(3, 8))
        assert _same(Ticks("-1.5e1"), Ticks(-15))
        assert _same(Ticks(3, -8), Ticks(-3, 8))
        assert _same(Ticks(-3, -8), Ticks(3, 8))
        assert _same(Ticks(True), Ticks(1))
        assert _same(Ticks(), Ticks(0))

    def check_ticks_is_a_rational_and_a_fraction_reads_it(self) -> None:
        for value in _CORE:
            assert Fraction(Ticks(value)) == value
            assert Fraction(Ticks(value), 3) == value / 3
            assert Fraction(Ticks(value)).numerator == Ticks(value).numerator

    def check_no_dict_and_a_raw_public_slot(self) -> None:
        t = Ticks(1, 4)
        assert not hasattr(t, "__dict__")
        assert t.ticks == TICKS_PER_WHOLE // 4 and type(t.ticks) is int
        with pytest.raises(AttributeError):
            t.other = 5  # type: ignore[attr-defined]


class CheckTicksUnaryIdentity:
    @pytest.mark.parametrize("value", _GRID)
    def check_unary_operators_answer_as_fraction(self, value: Fraction) -> None:
        t = Ticks(value)
        assert hash(t) == hash(value)
        assert str(t) == str(value)
        assert format(t) == format(value)
        assert float(t) == float(value) and type(float(t)) is float
        assert int(t) == int(value) and type(int(t)) is int
        assert math.trunc(t) == math.trunc(value)
        assert math.floor(t) == math.floor(value)
        assert math.ceil(t) == math.ceil(value)
        assert round(t) == round(value) and type(round(t)) is int
        assert bool(t) == bool(value)
        assert _same(abs(t), _expect(abs(value)))
        assert _same(-t, _expect(-value))
        assert _same(+t, _expect(+value))
        assert t.numerator == value.numerator and t.denominator == value.denominator
        assert t.as_integer_ratio() == value.as_integer_ratio()
        assert repr(t) == f"Ticks({value.numerator}, {value.denominator})"
        assert eval(repr(t)) == t

    @pytest.mark.parametrize("value", _CORE)
    def check_round_with_digits_and_limit_denominator(self, value: Fraction) -> None:
        t = Ticks(value)
        for digits in (-2, -1, 0, 1, 2, 3, 4):
            assert _same(_ticks_or_refusal(lambda: round(t, digits)), _expect(round(value, digits)))
        for cap in (1, 2, 3, 7, 16, 100, 3840, 10**6):
            assert _same(_ticks_or_refusal(lambda: t.limit_denominator(cap)), _expect(value.limit_denominator(cap)))
        assert _same(t.limit_denominator(), _expect(value.limit_denominator()))

    @pytest.mark.parametrize("value", _CORE)
    def check_format_specs_answer_as_fraction(self, value: Fraction) -> None:
        for spec in _SPECS:
            assert format(Ticks(value), spec) == format(value, spec), spec
            assert f"{Ticks(value):{spec}}" == f"{value:{spec}}"
        with pytest.raises(ValueError):
            format(Ticks(value), "<08.2f")  # alignment AND zero padding: Fraction refuses it too

    @pytest.mark.parametrize("value", _CORE)
    def check_pow_answers_as_fraction(self, value: Fraction) -> None:
        t = Ticks(value)
        for power in (-2, -1, 0, 1, 2, 3, Fraction(2), Fraction(1, 2), 0.5):
            assert _same(_ticks_answer(operator.pow, t, power), _expect(_fraction_answer(operator.pow, value, power)))
        for base in (2, Fraction(1, 2), 0.5, Ticks(1, 2)):
            expected = _fraction_answer(operator.pow, base, value)
            if type(base) is not Fraction:   # a Fraction base answers a Rational exponent itself and stays a Fraction
                expected = _expect(expected)
            assert _same(_ticks_answer(operator.pow, base, t), expected), base


class CheckTicksBinaryIdentity:
    @pytest.mark.parametrize("name", sorted(_BINARY))
    def check_core_pairs_on_every_operand_side(self, name: str) -> None:
        for a in _CORE:
            for b in _CORE:
                for left in _operand_forms(a):
                    for right in _operand_forms(b):
                        if type(left) is Ticks or type(right) is Ticks:
                            _check_pair(name, a, b, left, right)

    @pytest.mark.parametrize("name", sorted(_BINARY))
    def check_random_grid_pairs(self, name: str) -> None:
        for a, b in zip(_grid_sample(1, 3000), _grid_sample(2, 3000), strict=True):
            _check_pair(name, a, b, Ticks(a), Ticks(b))
            _check_pair(name, a, b, Ticks(a), b)
            _check_pair(name, a, b, a, Ticks(b))

    @pytest.mark.parametrize("name", sorted(_BINARY))
    def check_float_operands_on_either_side(self, name: str) -> None:
        for a in _CORE:
            for f in _FLOATS:
                for left, right in ((Ticks(a), f), (f, Ticks(a))):
                    fa, fb = (a, f) if type(left) is Ticks else (f, a)
                    expected = _fraction_answer(_BINARY[name], fa, fb)
                    actual = _ticks_answer(_BINARY[name], left, right)
                    assert _same(actual, expected), f"{left!r} {name} {right!r}: {actual!r} vs {expected!r}"

    def check_sum_min_max_and_sorted_agree(self) -> None:
        values = _grid_sample(3, 500)
        ticks = [Ticks(v) for v in values]
        assert _same(sum(ticks), _expect(sum(values)))
        assert _same(sum(ticks, Fraction(0)), _expect(sum(values)))
        assert _same(sum(ticks, Ticks(0)), _expect(sum(values)))
        assert min(ticks) == min(values) and max(ticks) == max(values)
        assert [Fraction(t) for t in sorted(ticks)] == sorted(values)
        mixed = ticks[:250] + values[250:]
        assert [Fraction(x) for x in sorted(mixed)] == sorted(values)

    def check_foreign_operands_are_not_implemented(self) -> None:
        t = Ticks(1, 4)
        assert t != "1/4" and not (t == "1/4")
        with pytest.raises(TypeError):
            t + "1/4"  # type: ignore[operator]
        with pytest.raises(TypeError):
            t < "1/4"  # type: ignore[operator]
        with pytest.raises(TypeError):
            t + 1j  # complex durations are undefined here (Fraction would widen to complex)


class CheckTicksHashAndContainers:
    def check_hash_identity_over_the_integer_range(self) -> None:
        rng = random.Random(4)
        for _ in range(20000):
            ticks = rng.randint(-(2**70), 2**70)
            assert fraction_hash(ticks) == hash(Fraction(ticks, TICKS_PER_WHOLE)), ticks
            assert fraction_str(ticks) == str(Fraction(ticks, TICKS_PER_WHOLE)), ticks

    def check_the_reserved_hash_is_substituted(self) -> None:
        assert hash(Ticks(-1)) == -2 == hash(Fraction(-1)) == fraction_hash(-TICKS_PER_WHOLE)
        assert hash(Ticks(0)) == 0 == hash(Fraction(0))
        assert hash(Ticks(1)) == 1 == hash(Fraction(1)) == hash(1)

    def check_dict_and_set_interoperate_with_fraction(self) -> None:
        by_fraction = {v: i for i, v in enumerate(_CORE)}
        for v in _CORE:
            assert by_fraction[Ticks(v)] == by_fraction[v]
        by_ticks = {Ticks(v): i for i, v in enumerate(_CORE)}
        for v in _CORE:
            assert by_ticks[v] == by_ticks[Ticks(v)]
        merged = set(_CORE) | {Ticks(v) for v in _CORE}
        assert len(merged) == len(set(_CORE))
        assert {Ticks(1, 4), Fraction(1, 4), Ticks(2, 8)} == {Fraction(1, 4)}
        assert sorted({Ticks(v) for v in _CORE}) == sorted(set(_CORE))

    def check_pickle_and_copy_round_trip(self) -> None:
        for v in _CORE:
            t = Ticks(v)
            back = pickle.loads(pickle.dumps(t))
            assert type(back) is Ticks and _same(back, t)
            assert copy.copy(t) is t and copy.deepcopy(t) is t
            assert pickle.loads(pickle.dumps({t: [t, v]})) == {v: [v, v]}


class CheckTicksRefusals:
    """Inputs the type MUST reject (E007): off-grid values are bugs, never roundings."""

    @pytest.mark.parametrize("numerator,denominator", [(1, 7), (1, 9), (2, 14), (1, 7680), (5, 1024 * 5)])
    def check_off_grid_ratio_is_refused(self, numerator: int, denominator: int) -> None:
        with pytest.raises(AssertionError, match="off the 3840-tick grid"):
            Ticks(numerator, denominator)
        with pytest.raises(AssertionError, match="off the 3840-tick grid"):
            ticks_of(numerator, denominator)
        with pytest.raises(AssertionError, match="off the 3840-tick grid"):
            Ticks(Fraction(numerator, denominator))
        with pytest.raises(AssertionError, match="off the 3840-tick grid"):
            Ticks(f"{numerator}/{denominator}")

    @pytest.mark.parametrize("value", [0.1, 0.2, 1 / 3, "0.01", "1e-3"])   # the STRING "0.1" is 1/10, on the grid
    def check_off_grid_decimal_is_refused(self, value: object) -> None:
        with pytest.raises(AssertionError, match="off the 3840-tick grid"):
            Ticks(value)

    def check_off_grid_results_leave_the_grid_as_fractions(self) -> None:
        """Arithmetic never refuses: an off-grid result is the exact Fraction, and it comes back
        onto the grid as a Ticks the moment a result lands there again."""
        seventh = Ticks(1, 4) * Fraction(1, 7)
        assert type(seventh) is Fraction and seventh == Fraction(1, 28)
        assert type(Ticks(1, 4) / 7) is Fraction and Ticks(1, 4) / 7 == Fraction(1, 28)
        assert type(Ticks(1, 4) / 2) is Ticks and Ticks(1, 4) / 2 == Fraction(1, 8)
        assert type(Ticks(1, 4) / Fraction(7)) is Fraction and Ticks(1, 4) / Fraction(7) == Fraction(1, 28)
        assert Ticks(1, 8) / Fraction(7, 8) == Fraction(1, 7)      # an onset over a 7/8 bar: a ratio
        assert type(Ticks(1, 3) ** 3) is Fraction and Ticks(1, 3) ** 3 == Fraction(1, 27)
        assert type(Ticks(1, 4) + Fraction(1, 7)) is Fraction and Ticks(1, 4) + Fraction(1, 7) == Fraction(11, 28)
        assert type(Ticks(1, 4) - Fraction(1, 7)) is Fraction and Fraction(1, 7) - Ticks(1, 4) == Fraction(-3, 28)
        assert Ticks(1, 4) < Fraction(2, 7) and Fraction(2, 7) > Ticks(1, 4) and Ticks(1, 4) != Fraction(2, 7)
        back = seventh * 7
        assert type(back) is Fraction and back == Fraction(1, 4)   # a Fraction's own product stays a Fraction ...
        assert type(Ticks(1, 4) * Fraction(7, 7)) is Ticks            # ... a Ticks's lands back on the grid
        assert type(Ticks(1, 4).limit_denominator(7)) is Ticks        # 1/4 survives the cap
        with pytest.raises(AssertionError, match="off the 3840-tick grid"):
            Ticks(seventh)                                          # only CONSTRUCTING a time off the grid refuses

    def check_zero_divisor_and_garbage_match_fraction(self) -> None:
        with pytest.raises(ZeroDivisionError):
            Ticks(1, 0)
        with pytest.raises(ZeroDivisionError):
            Ticks(1, 4) / Ticks(0)
        with pytest.raises(ZeroDivisionError):
            Ticks(1, 4) / 0
        with pytest.raises(ZeroDivisionError):
            Ticks(1, 4) // Ticks(0)
        with pytest.raises(ZeroDivisionError):
            Ticks(1, 4) % 0
        with pytest.raises(ZeroDivisionError):
            Ticks(0) ** -1
        with pytest.raises(ValueError):
            Ticks("three eighths")
        with pytest.raises(TypeError):
            Ticks(None)  # type: ignore[arg-type]
