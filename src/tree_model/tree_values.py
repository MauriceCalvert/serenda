"""Public values and exact finite planning primitives."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from json import dumps
from math import lcm
from re import fullmatch
from collections.abc import Mapping
from typing import Iterator


class TreeError(ValueError):
    """An addressed grammar, planning or output diagnostic."""

    def __init__(self, kind: str, address: str, message: str) -> None:
        self.kind, self.address = kind, address
        super().__init__(f"{kind} at {address}: {message}")


def require(ok: object, address: str, message: str, kind: str = "grammar") -> None:
    if not ok:
        raise TreeError(kind, address, message)


def exact(value: object) -> Fraction:
    require(type(value) is int or type(value) is str and fullmatch(r"[+-]?\d+(?:/\d+)?", value),
            "time", f"expected integer or rational, got {value!r}")
    try:  # lawcheck: L001 Translate input arithmetic errors into grammar diagnostics.
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise TreeError("grammar", "time", str(error)) from error


def json_value(value: object) -> object:
    if isinstance(value, Mapping):
        return {key: json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(item) for item in value]
    return str(value) if isinstance(value, Fraction) else value


def canonical(value: object) -> str:
    return dumps(json_value(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def ranked(seed: int, address: str, decision: str, options: list[tuple]) -> Iterator:
    """Weighted permutation with rejection sampling and stable typed IDs."""
    pool = sorted(options, key=lambda pair: canonical(pair[0]).encode("utf-8"))
    counter = 0
    ceiling = 1 << 256
    while pool:
        total = sum(weight for _, weight in pool)
        require(0 < total <= ceiling, address, "invalid weight sum")
        bound = ceiling - ceiling % total
        while True:
            data = canonical([1, seed, address, decision, counter]).encode("utf-8")
            sample = int.from_bytes(sha256(data).digest(), "big")
            counter += 1
            if sample < bound:
                break
        cursor = sample % total
        for index, (_, weight) in enumerate(pool):
            if cursor < weight:
                yield pool.pop(index)[0]
                break
            cursor -= weight


@dataclass(frozen=True)
class TreeRequest:
    genre: str
    seed: int
    home: str
    formation: str
    consort: str
    variant: str | None = None
    metre: tuple[int, int] | None = None
    tempo: int | None = None
    min_bars: int | None = None
    max_bars: int | None = None
    min_seconds: Fraction | None = None
    max_seconds: Fraction | None = None


@dataclass(frozen=True)
class Attack:
    onset: Fraction
    duration: Fraction
    pitch: int
    part: int
    actuator: str
    owner: str
    identity: str


@dataclass(frozen=True)
class TreeComposition:
    plan: dict
    notes: tuple[Attack, ...]
    check: dict


@dataclass  # L022-exempt Monotone budget shared by planner branches.
class Budget:
    limits: dict
    states: int = 0
    steps: int = 0
    denominator: int = 1

    def spend(self, address: str, *, state: bool = False) -> None:
        self.steps += int(not state)
        self.states += int(state)
        require(self.steps <= self.limits["max_steps"], address, "max_steps exhausted", "solver_limit")
        require(self.states <= self.limits["max_states"], address, "max_states exhausted", "solver_limit")

    def time(self, value: Fraction, address: str) -> Fraction:
        self.denominator = lcm(self.denominator, value.denominator)
        require(self.denominator <= self.limits["max_denominator"], address,
                "common time denominator exceeds max_denominator", "solver_limit")
        return value
