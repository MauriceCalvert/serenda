# Degree convention: 1-based (tonic=1, leading tone=7)

"""Head-class QUOTA and per-draw schedule (subject_gesture_first.md section 3 fork 2, #0350).

The prior over the six head classes is their Bach corpus SHARE (summed head_shape_top counts,
gesture_source), scaled by the genre's `archetype_bias`. A LARGEST-REMAINDER (Hamilton) quota
turns the weighted prior into EXACT per-class counts over N draws, spread evenly across the draws.
This is the #0350 lesson made structural: sampling the frequency peak buries character (Stage-G2,
ear-refuted), so instead the composer SELECTS across the classes by a proportional quota -- no
class dropped, the rare class never starved and never forced first.
"""
from collections import Counter

from counterpoint.gesture_source import HEAD_CLASSES, classify, shapes_by_count

# archetype_bias (the genre YAML key) -> per-class multiplier on the corpus prior. A class the
# row does not name keeps 1.0; an unknown archetype leaves the corpus prior unscaled.
_ARCHETYPE_BIAS: dict[str, dict[str, float]] = {
    "scalar":   {"scale": 2.0, "neighbour": 1.5},
    "sequence": {"resolved_leap": 1.6, "arpeggio": 1.2, "scale": 1.2},
    "triadic":  {"arpeggio": 2.0, "octave_frame": 1.5, "resolved_leap": 1.3},
    "compound": {},
    "mixed":    {},
}


def corpus_prior() -> dict[str, float]:
    """The Bach head-class shares: summed head_shape_top counts per class, normalised."""
    counts: Counter = Counter()
    for pairs in shapes_by_count().values():
        for shape, count in pairs:
            counts[classify(shape)] += count
    total = sum(counts.values())
    assert total > 0, "head_source classified no shapes; regenerate subject_geometry.yaml"
    return {c: counts.get(c, 0) / total for c in HEAD_CLASSES}


def class_weights(archetype: str) -> dict[str, float]:
    """The corpus prior scaled by the archetype_bias and renormalised (zero-weight classes drop)."""
    bias = _ARCHETYPE_BIAS.get(archetype, {})
    weighted = {c: p * bias.get(c, 1.0) for c, p in corpus_prior().items()}
    total = sum(weighted.values())
    assert total > 0, f"no positive class weight for archetype {archetype!r}"
    return {c: v / total for c, v in weighted.items() if v > 0}


def _hamilton(n: int, weights: dict[str, float]) -> dict[str, int]:
    """Largest-remainder apportionment of n draws over the weights: floor each ideal share, then
    hand the shortfall to the largest fractional remainders. Sum is exactly n."""
    ideal = {c: weights[c] * n for c in weights}
    quota = {c: int(ideal[c]) for c in weights}
    shortfall = n - sum(quota.values())
    for c in sorted(weights, key=lambda k: ideal[k] - quota[k], reverse=True)[:shortfall]:
        quota[c] += 1
    return quota


def schedule(n: int, archetype: str) -> list[str]:
    """A class schedule of length n: exact Hamilton quotas, spread evenly across the draws so no
    class is blocked (each class's slots sit at evenly spaced fractional positions)."""
    assert n >= 1, f"schedule length {n} must be >= 1"
    quota = _hamilton(n, class_weights(archetype))
    placed: list[tuple[float, str]] = []
    for cls, count in quota.items():
        for i in range(count):
            placed.append(((i + 0.5) / count, cls))
    placed.sort()
    out = [cls for _, cls in placed]
    assert len(out) == n, f"schedule produced {len(out)} classes, expected {n}"
    return out
