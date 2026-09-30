# Degree convention: 1-based (tonic=1, leading tone=7)

"""Head-class QUOTA and per-draw schedule (subject_gesture_first.md section 3 fork 2, #0350).

The prior over the six head classes is their Bach corpus SHARE (summed head_shape_top counts,
gesture_source), scaled by the genre's `archetype_bias`. A LARGEST-REMAINDER (Hamilton) quota
turns the weighted prior into EXACT per-class counts over N draws, spread evenly across the draws.
This is the #0350 lesson made structural: sampling the frequency peak buries character (Stage-G2,
ear-refuted), so instead the composer SELECTS across the classes by a proportional quota -- no
class dropped, the rare class never starved and never forced first.

Three CORES carry the arithmetic over any head table: `prior_of` (the pooled class shares of a shape
table), `class_weights_over` (a prior under an archetype's bias) and `schedule_over` (the spread Hamilton
quota of those weights). `corpus_prior`, `class_weights` and `schedule` are those cores over the canons'
head_source, exactly as before; the library reads the same cores over its own voice-faithful heads
(counterpoint.subject_heads_library.library_prior / library_schedule, subject_quality_first.md P3).
"""
from collections import Counter
from collections.abc import Mapping, Sequence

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


def prior_of(shapes: Mapping[int, Sequence[tuple[tuple[int, ...], int]]]) -> dict[str, float]:
    """The head-class shares of a shape table (per note-count, (shape, count) pairs): the counts summed
    per class over every note-count, normalised."""
    counts: Counter = Counter()
    for pairs in shapes.values():
        for shape, count in pairs:
            counts[classify(shape)] += count
    total = sum(counts.values())
    assert total > 0, "the head table classified no shapes; regenerate it"
    return {c: counts.get(c, 0) / total for c in HEAD_CLASSES}


def corpus_prior() -> dict[str, float]:
    """The Bach head-class shares: summed head_shape_top counts per class, normalised."""
    return prior_of(shapes_by_count())


def class_weights_over(prior: Mapping[str, float], archetype: str) -> dict[str, float]:
    """*prior* scaled by the archetype_bias and renormalised (zero-weight classes drop)."""
    bias = _ARCHETYPE_BIAS.get(archetype, {})
    weighted = {c: p * bias.get(c, 1.0) for c, p in prior.items()}
    total = sum(weighted.values())
    assert total > 0, f"no positive class weight for archetype {archetype!r}"
    return {c: v / total for c, v in weighted.items() if v > 0}


def class_weights(archetype: str) -> dict[str, float]:
    """The corpus prior scaled by the archetype_bias and renormalised (zero-weight classes drop)."""
    return class_weights_over(corpus_prior(), archetype)


def _hamilton(n: int, weights: dict[str, float]) -> dict[str, int]:
    """Largest-remainder apportionment of n draws over the weights: floor each ideal share, then
    hand the shortfall to the largest fractional remainders. Sum is exactly n."""
    ideal = {c: weights[c] * n for c in weights}
    quota = {c: int(ideal[c]) for c in weights}
    shortfall = n - sum(quota.values())
    for c in sorted(weights, key=lambda k: ideal[k] - quota[k], reverse=True)[:shortfall]:
        quota[c] += 1
    return quota


def schedule_over(n: int, weights: Mapping[str, float]) -> list[str]:
    """A class schedule of length n over *weights*: exact Hamilton quotas, spread evenly across the draws
    so no class is blocked (each class's slots sit at evenly spaced fractional positions)."""
    assert n >= 1, f"schedule length {n} must be >= 1"
    quota = _hamilton(n, dict(weights))
    placed: list[tuple[float, str]] = []
    for cls, count in quota.items():
        for i in range(count):
            placed.append(((i + 0.5) / count, cls))
    placed.sort()
    out = [cls for _, cls in placed]
    assert len(out) == n, f"schedule produced {len(out)} classes, expected {n}"
    return out


def schedule(n: int, archetype: str) -> list[str]:
    """A class schedule of length n over the corpus prior under *archetype*'s bias (schedule_over)."""
    return schedule_over(n, class_weights(archetype))
