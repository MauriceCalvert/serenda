"""The enforcement comparison's PURE half: a two-sample KS test (S9).

Compose N seeds, measure each piece's own rate, compare the DISTRIBUTION against the
corpus -- spread as well as centre. A scalar model passes a mean test and fails this one,
which is exactly why it is the check to write first. KS is the right test because it is
sensitive to SHAPE, not only to location.

Only the arithmetic lives here. The planned composing half (`tools/distribution_check.py`) was
never built, and its first consumer, the rhythm plan, was refused 2026-09-15
(planner_authority_rejected.md S9). The arithmetic stays as D018's distribution-test helper.

**E008 applies.** This compares a run against the CORPUS, never against a previous run's
output. It is not a golden file and must never become one.
"""

# Read only by this module's two functions (L002).
_KS_C:         float = 1.36   # the asymptotic KS coefficient at alpha = 0.05
_SD_RATIO_LO:  float = 0.71   # 1/sqrt(2), rounded inward
_SD_RATIO_HI:  float = 1.41   # sqrt(2), rounded inward
_SEEDS_DEFAULT:  int = 60     # the DEFAULT for --seeds, not a second source of truth


def ks_two_sample_exceeds(*, a: tuple[float, ...], b: tuple[float, ...],
                          c_alpha: float = _KS_C) -> bool:
    """True when the two samples differ beyond the alpha-0.05 critical distance.

    The axis REJECTS when this returns True. The asymptotic form is deliberate: at n = 60
    against m = 239 it is accurate enough for a go/no-go gate, and transcribing the exact
    Kolmogorov series would add a page of numerics to a test whose subject is already a
    proxy. No new dependency -- pyproject pins numpy only, and there is no scipy.
    """
    xs = sorted(set(a) | set(b))
    n, m = len(a), len(b)
    assert n > 0 and m > 0, "both samples must be non-empty"
    d = max(
        abs(sum(1 for v in a if v <= x) / n - sum(1 for v in b if v <= x) / m)
        for x in xs
    )
    return d > c_alpha * ((n + m) / (n * m)) ** 0.5


def _sd(*, xs: tuple[float, ...]) -> float:
    """The sample standard deviation (n - 1 denominator)."""
    assert len(xs) > 1, "a standard deviation needs at least two values"
    mean = sum(xs) / len(xs)
    return (sum((v - mean) ** 2 for v in xs) / (len(xs) - 1)) ** 0.5


def spread_is_acceptable(*, drawn: tuple[float, ...], corpus: tuple[float, ...]) -> bool:
    """True when sd(drawn) / sd(corpus) sits within [1/sqrt(2), sqrt(2)].

    A scalar model gives a ratio of exactly 0.0, far below the floor -- which is the
    failure this half exists to name and what its reject fixture asserts.
    """
    denominator = _sd(xs=corpus)
    assert denominator > 0.0, "the corpus sample has no spread to compare against"
    return _SD_RATIO_LO <= _sd(xs=drawn) / denominator <= _SD_RATIO_HI
