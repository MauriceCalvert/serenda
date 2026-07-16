"""The mined-distribution kernel (recipe_driven_realizer.md S4.1).

A `Dist` is a mined weighted distribution -- `(key, weight)` pairs, keys ascending,
weights summing to 100. `spread()` places the keys maximally-evenly across 100 slots by
largest-deficit sequential apportionment (a total-ordered, float-free generalisation of
Bjorklund to k>2 symbols); `pick(index)` reads one slot. Pure and deterministic: same index
-> same key, no RNG, no float (A005). Walking `spread()` at CONSECUTIVE offsets reproduces
the mined proportions finite-exact over any 100 consecutive picks (S6.1).
"""
from __future__ import annotations

from dataclasses import dataclass

Key = int | str                        # int: a note-value denom / a semitone; str: a token
SPREAD_PERIOD: int = 100               # weights sum to 100 (grammar_yaml_schema.md S2)


@dataclass(frozen=True)
class Dist:
    """Keys ascending & unique; weights each in 1..100 and summing to SPREAD_PERIOD."""
    pairs: tuple[tuple[Key, int], ...]

    def __post_init__(self) -> None:
        assert self.pairs, "a Dist needs at least one (key, weight) pair; got none"
        keys = [k for k, _ in self.pairs]
        assert all(keys[i] < keys[i + 1] for i in range(len(keys) - 1)), (
            f"Dist keys must be strictly ascending & unique; got {keys!r} -- "
            f"canonicalise with make_dist(weights=...), do not build Dist from raw YAML order"
        )
        weights = [w for _, w in self.pairs]
        assert all(1 <= w <= SPREAD_PERIOD for w in weights), (
            f"each Dist weight must be in 1..{SPREAD_PERIOD}; got {weights!r}"
        )
        assert sum(weights) == SPREAD_PERIOD, (
            f"Dist weights must sum to {SPREAD_PERIOD}; got {weights!r} summing to "
            f"{sum(weights)} -- renormalise (largest-remainder) before constructing"
        )

    def spread(self) -> tuple[Key, ...]:
        """The 100-slot maximally-even placement (largest-deficit apportionment, S4.1). The
        key with the largest integer deficit `w_k*(i+1) - emitted_k*100` wins slot i; ties go
        to the smallest key (its lower index, the pairs being sorted). No float, no RNG."""
        keys = [k for k, _ in self.pairs]
        weights = [w for _, w in self.pairs]
        emitted = [0] * len(keys)
        out: list[Key] = []
        for i in range(SPREAD_PERIOD):
            best = 0
            best_deficit = weights[0] * (i + 1) - emitted[0] * SPREAD_PERIOD
            for k in range(1, len(keys)):
                deficit = weights[k] * (i + 1) - emitted[k] * SPREAD_PERIOD
                if deficit > best_deficit:
                    best_deficit, best = deficit, k
            emitted[best] += 1
            out.append(keys[best])
        return tuple(out)

    def pick(self, *, index: int) -> Key:
        """The key at `index` of the spread (wrapping) -- pure, finite, RNG-free."""
        return self.spread()[index % SPREAD_PERIOD]


def make_dist(*, weights: dict[Key, int]) -> Dist:
    """Canonicalise a mined `{key: weight}` map into a `Dist` (keys sorted ascending), so
    YAML/dict insertion order never reaches the selector (S4.3). Homogeneous keys only."""
    return Dist(pairs=tuple(sorted(weights.items(), key=lambda kv: kv[0])))
