"""Region statistics for the gesture ruler (finding #118, D1).

Pure numeric helpers over regions (lists of equal-length feature vectors): z-score
across a pooled set, centroid, Euclidean distance, leave-one-out nearest-centroid
balanced accuracy, and a permutation p-value -- the validated separation statistics
(validate_method2.py, a deleted research script: `git show
0d63d788:src/corpus/research/validate_method2.py`) -- plus a set-vs-region MEMBERSHIP scorer (new for D1): the
nearest composer region to a generated set's centroid, the acceptance semantics the
prototype lacked. All RNG is passed in (seeded by the caller), never module-global.
"""

import math
import random
from statistics import mean, pstdev

Region = list[list[float]]


def zscore(regions: list[Region]) -> list[Region]:
    """Z-score every feature across the POOLED rows of all regions (one shared
    scale), returning the regions re-scaled in the same shape."""
    pooled = [row for region in regions for row in region]
    dim = len(pooled[0])
    mu = [mean(row[j] for row in pooled) for j in range(dim)]
    sd = [pstdev(row[j] for row in pooled) or 1.0 for j in range(dim)]
    return [[[(row[j] - mu[j]) / sd[j] for j in range(dim)] for row in region]
            for region in regions]


def centroid(region: Region) -> list[float]:
    """The per-feature mean vector of a region."""
    dim = len(region[0])
    return [mean(row[j] for row in region) for j in range(dim)]


def distance(a: list[float], b: list[float]) -> float:
    """Euclidean distance between two equal-length vectors."""
    return math.sqrt(sum((a[j] - b[j]) ** 2 for j in range(len(a))))


def loo_accuracy(a: Region, b: Region) -> float:
    """Leave-one-out nearest-centroid BALANCED accuracy: how often a held-out point
    is nearer its own region's centroid than the other's (0.5 = chance)."""
    ca = sum(distance(x, centroid(a[:i] + a[i + 1:])) < distance(x, centroid(b))
             for i, x in enumerate(a)) / len(a)
    cb = sum(distance(x, centroid(b[:i] + b[i + 1:])) < distance(x, centroid(a))
             for i, x in enumerate(b)) / len(b)
    return 0.5 * (ca + cb)


def permutation_p(a: Region, b: Region, observed: float,
                  rng: random.Random, trials: int = 1000) -> float:
    """The fraction of label-shuffles whose centroid distance is >= ``observed`` --
    a small p means the composer split, not chance, explains the separation."""
    pool = a + b
    k = len(a)
    hits = 0
    for _ in range(trials):
        rng.shuffle(pool)
        hits += distance(centroid(pool[:k]), centroid(pool[k:])) >= observed
    return hits / trials


def separate(a: Region, b: Region, rng: random.Random) -> tuple[float, float, float]:
    """(centroid distance, permutation p, LOO accuracy) for two regions, z-scored
    on their shared pooled scale."""
    az, bz = zscore([a, b])
    d = distance(centroid(az), centroid(bz))
    return d, permutation_p(az, bz, d, rng), loo_accuracy(az, bz)


def membership(sample: Region, regions: dict[str, Region]) -> list[tuple[str, float]]:
    """Rank composer regions by their centroid's distance to the ``sample`` set's
    centroid, all z-scored on one shared scale -- the acceptance question 'whose
    region does this output land in?'. Nearest first."""
    names = list(regions)
    scaled = zscore([sample] + [regions[n] for n in names])
    sample_c = centroid(scaled[0])
    ranked = [(names[i], distance(sample_c, centroid(scaled[i + 1])))
              for i in range(len(names))]
    return sorted(ranked, key=lambda nd: nd[1])
