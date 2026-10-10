"""Does CHORDING follow the MATERIAL? (W4-01 Part A.) Over one movement's onsets and the fuzzy occurrences of its
seeds (`analysis.pattern.pattern_partial`):

- ALIGNED PAIRS: two occurrences of one seed align, onset for onset, every shape point both matched; a pair of
  distinct onsets keeps its best SIMILARITY (the lower of its two occurrences') over every seed that aligns it.
- AGREEMENT: both chords or both single. Its NULL keeps one side and draws the other from the same staff at the same
  metric position (beat) in the same movement: P(agree) = p if the kept side is a chord, else 1 - p, p that class's
  chord rate -- in closed form, so the expected count and its variance are exact sums.
- PREDICTION, in time order: each onset aligned with some EARLIER onset takes the most similar earlier partner (the
  latest on a tie) as its prediction; the table counts (partner chord?, onset chord?).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction

from analysis.pattern.pattern_partial import Occurrence
from analysis.pattern.pattern_points import Onset


@dataclass(frozen=True)
class Pair:
    """Two aligned onsets (earlier first) and the best similarity aligning them."""
    a: int
    b: int
    similarity: float


def aligned(occs: list[Occurrence]) -> list[Pair]:
    """Every aligned pair of distinct onsets over the occurrences of every seed (module docstring)."""
    by_seed: dict[int, list[Occurrence]] = defaultdict(list)
    for o in occs:
        by_seed[o.seed].append(o)
    best: dict[tuple[int, int], float] = {}
    for group in by_seed.values():
        maps = [(dict(o.pairs), o.similarity) for o in group]
        for x in range(len(maps)):
            for y in range(x + 1, len(maps)):
                (mx, sx), (my, sy) = maps[x], maps[y]
                sim = min(sx, sy)
                for j in mx.keys() & my.keys():
                    a, b = sorted((mx[j], my[j]))
                    if a != b and best.get((a, b), -1.0) < sim:
                        best[(a, b)] = sim
    return [Pair(a=a, b=b, similarity=s) for (a, b), s in sorted(best.items())]


def class_rates(found: tuple[Onset, ...]) -> dict[tuple[int, Fraction], float]:
    """The chord rate per (staff, beat) class of the movement."""
    n: Counter[tuple[int, Fraction]] = Counter((o.staff, o.beat) for o in found)
    c: Counter[tuple[int, Fraction]] = Counter((o.staff, o.beat) for o in found if o.chord)
    return {k: c[k] / n[k] for k in n}


def agreement(pairs: list[Pair], found: tuple[Onset, ...]) -> tuple[int, float, float, int]:
    """(agreements, expected under the null, its variance, pairs) -- the null redraws the LATER side."""
    rates = class_rates(found)
    hits, mean, var = 0, 0.0, 0.0
    for p in pairs:
        a, b = found[p.a], found[p.b]
        rate: float = rates[(b.staff, b.beat)]
        q: float = rate if a.chord else 1 - rate
        hits += a.chord == b.chord
        mean += q
        var += q * (1 - q)
    return hits, mean, var, len(pairs)


def predictions(pairs: list[Pair], found: tuple[Onset, ...]) -> dict[int, int]:
    """Each onset aligned with an earlier one -> its most similar earlier partner (the latest on a tie)."""
    best: dict[int, tuple[float, int]] = {}
    for p in pairs:
        key = (p.similarity, p.a)
        if p.b not in best or key > best[p.b]:
            best[p.b] = key
    return {b: a for b, (_s, a) in best.items()}
