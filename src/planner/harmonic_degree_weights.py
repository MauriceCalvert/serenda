"""The degree-aware weight on the root-motion walk (data/harmony/degree_weights.yaml).

The walk's measured grammar is by motion CLASS, which cannot say 'avoid the major triads of a minor key'. This
module owns the per-degree COST that can: a weight in (0, 1] per mode and degree, a degree absent weighing 1.0.
The sampler (`planner.harmonic_grammar_sampler`) scales a class by the mean weight of its candidates and picks
within it by weight. Equal weights draw with `rng.choice`, exactly the draw the walk made before this module, so a
mode with no entry (every major walk) consumes the same random numbers as it did."""
from __future__ import annotations

from pathlib import Path

from common.constants import _ROOT
from common.yaml_cache import read_yaml
from rng import RngSource
from theory.harmony_scale import parse_key

_WEIGHTS_PATH: Path = _ROOT / "data" / "harmony" / "degree_weights.yaml"
_DRAW_RESOLUTION: int = 10_000     # RngSource has no random(): integer tickets, as the sampler's own draws
_DEGREES: range = range(1, 8)


def _table() -> dict[str, dict[int, float]]:
    """mode -> degree -> weight, validated; the file's absent modes weigh nothing."""
    assert _WEIGHTS_PATH.is_file(), f"degree weights not found: {_WEIGHTS_PATH}"
    raw = read_yaml(_WEIGHTS_PATH)
    assert isinstance(raw, dict), f"{_WEIGHTS_PATH} must map mode -> degree -> weight"
    for mode, degrees in raw.items():
        assert mode in ("major", "minor"), f"{_WEIGHTS_PATH}: unknown mode {mode!r}"
        assert isinstance(degrees, dict), f"{_WEIGHTS_PATH}: {mode} must map degree -> weight"
        for degree, weight in degrees.items():
            assert degree in _DEGREES, f"{_WEIGHTS_PATH}: {mode} degree {degree!r} is not 1-7"
            assert isinstance(weight, (int, float)) and 0.0 < weight <= 1.0, (
                f"{_WEIGHTS_PATH}: {mode} degree {degree} weight {weight!r} must be in (0, 1]")
    return {mode: {int(d): float(w) for d, w in degrees.items()} for mode, degrees in raw.items()}


def degree_weight(*, key: str, degree: int) -> float:
    """The weight of landing on *degree* of *key*: 1.0 unless the key's mode names it."""
    return _table().get(parse_key(key)[1], {}).get(degree, 1.0)


def mean_weight(*, key: str, degrees: list[int]) -> float:
    """The mean weight of *degrees*: what scales their motion class's chance."""
    assert degrees, "mean_weight over no degrees"
    return sum(degree_weight(key=key, degree=d) for d in degrees) / len(degrees)


def choose(*, cands: list[tuple[int, int]], key: str, rng: RngSource) -> tuple[int, int]:
    """One (degree, signed motion) from *cands*, by degree weight; `rng.choice` when the weights are equal."""
    weights: list[float] = [degree_weight(key=key, degree=degree) for degree, _signed in cands]
    if len(set(weights)) == 1:
        return rng.choice(cands)
    ticket: int = rng.randrange(_DRAW_RESOLUTION)
    total: float = sum(weights)
    cumulative: float = 0.0
    for cand, weight in zip(cands, weights):
        cumulative += weight / total
        if ticket < cumulative * _DRAW_RESOLUTION:
            return cand
    return cands[-1]
