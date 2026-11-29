# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The capriccio subject composer's line: an idea as diatonic levels and note values, and the draws every part shares.

An `Idea` is key-free: LEVELS count diatonic steps (7 a octave) and the key and first degree are applied only when
it is realised and judged, through the subject composers' own single-line legality (`counterpoint.gesture_legal`).
"""
from __future__ import annotations

import random
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from typing import TypeVar

from counterpoint.gesture_legal import is_legal
from counterpoint.gesture_spin import weighted_key

_K = TypeVar("_K")
_DEGREES: int = 7
# Unsigned diatonic size -> the class the variation counts are kept in (tools/research/toccata_variation.py: R S 3 5 W).
_CLASS_OF_SIZE: tuple[str, ...] = ("R", "S", "3", "5", "5")
_WIDE: str = "W"


@dataclass(frozen=True)
class Idea:
    """A line: diatonic LEVELS, one note VALUE each (the last is the held close), and the silence before it."""
    levels: tuple[int, ...]
    values: tuple[Fraction, ...]
    lead: Fraction = Fraction(0)

    def __post_init__(self) -> None:
        assert len(self.levels) == len(self.values) >= 2, (
            f"an idea needs at least two notes and one value per note: {len(self.levels)} levels, "
            f"{len(self.values)} values")
        assert all(v > 0 for v in self.values) and self.lead >= 0, f"non-positive value or negative lead: {self}"

    @property
    def intervals(self) -> tuple[int, ...]:
        return tuple(b - a for a, b in zip(self.levels, self.levels[1:]))

    @property
    def length(self) -> Fraction:
        return self.lead + sum(self.values, Fraction(0))


def size_class(size: int) -> str:
    """The class of an unsigned diatonic interval: R, S (a second), 3, 5 (a fourth or fifth) or W (wider)."""
    assert size >= 0, f"size_class takes an unsigned size, got {size}"
    return _CLASS_OF_SIZE[size] if size < len(_CLASS_OF_SIZE) else _WIDE


def draw(counts: Mapping[_K, int], rng: random.Random) -> _K:
    """One key of *counts* drawn by its count: the subject composers' one weighted draw (`weighted_key`)."""
    keys: list[_K] = sorted(counts, key=str)
    return weighted_key({k: float(counts[k]) for k in keys}, keys, rng)


def chance(odds: tuple[int, int], rng: random.Random) -> bool:
    """True with the probability hits/of, drawn on integers so a seed replays exactly."""
    hits, of = odds
    return rng.randrange(of) < hits


def degree_at(first_degree: int, level: int) -> int:
    """The degree a level lands on, the idea's first note being *first_degree* at level 0."""
    return (first_degree - 1 + level) % _DEGREES + 1  # lawcheck: L028 diatonic-degree wrap (an identity)


def legal(idea: Idea, first_degree: int, key: str, metre: tuple[int, int]) -> bool:
    """The idea passes the subject composers' single-line legality in *key*, its LEVELS counted in the line whose
    level 0 is *first_degree* (an idea inside a line need not start at level 0)."""
    rel: tuple[int, ...] = tuple(lv - idea.levels[0] for lv in idea.levels)
    return is_legal(tuple(degree_at(first_degree, lv) for lv in idea.levels), rel, idea.values, key, metre)
