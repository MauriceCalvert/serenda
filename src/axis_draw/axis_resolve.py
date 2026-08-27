"""The piece's drawn rates (S6.1, S6.6).

The hierarchical draw is what this buys: a single pooled rate reproduces the corpus mean
and no individual piece -- the failure that killed row A4's flagship -- and the equal-bar
class overdisperses at a chi-squared/df of 11.35 against the ~1 a shared rate would give.
"""
from dataclasses import dataclass

from axis_draw.axis_artefact import MovementRow, PlannerAxes
from axis_draw.axis_hull import blend_vectors
from axis_draw.axis_streams import axis_rng
from common.constants import RATE_SUM_TOLERANCE, SEED_AXIS_HULL_SALT

_LEAD_AXES: tuple[str, ...] = ("lead_upper", "lead_lower", "lead_equal")


@dataclass(frozen=True)
class DrawnRates:
    """The piece's own three density-class rates. Sums to 1."""

    upper: float
    lower: float
    equal: float

    def __post_init__(self) -> None:
        assert abs(self.upper + self.lower + self.equal - 1.0) < RATE_SUM_TOLERANCE, (
            f"drawn rates sum to {self.upper + self.lower + self.equal}, not 1")
        assert min(self.upper, self.lower, self.equal) >= 0.0, (
            f"a negative rate is not a rate: {(self.upper, self.lower, self.equal)}")


def resolve_blend(
    *, seed: int, axes: PlannerAxes
) -> tuple[tuple[float, ...], tuple[MovementRow, ...], tuple[float, ...]]:
    """THE piece's blended parameter vector, source rows, and simplex weights.

    R4e's coherence argument is over the WHOLE vector -- the three lead rates, the density
    centre, the register centres -- so every consumer must read the SAME blend or the
    coherence is prose rather than behaviour. This is that single site; `resolve_rates`
    and the density centre both read it, and neither draws its own.

    The hull blend has its own stream (SEED_AXIS_HULL_SALT), so the per-slot class draws
    (SEED_AXIS_LEAD_SALT) are independent of it. Routing both through one salt would make
    the blend and the draws the same stream, which is precisely what S6.3 forbids.
    """
    return blend_vectors(rng=axis_rng(seed=seed, salt=SEED_AXIS_HULL_SALT), axes=axes)


def resolve_rates(*, seed: int, axes: PlannerAxes) -> DrawnRates:
    """The three density-class rates, renormalised to sum to exactly 1.

    The renormalisation is not cosmetic: the three mined per-movement columns each sum to
    1 per row, but a convex blend of three rows sums to 1 only up to floating-point error.
    """
    vector, _rows, _weights = resolve_blend(seed=seed, axes=axes)
    raw = tuple(vector[axes.column(name=name)] for name in _LEAD_AXES)
    total = sum(raw)
    assert total > 0, (
        f"{axes.slice_name}: the three lead rates sum to {total}; a piece must lead "
        f"somewhere")
    return DrawnRates(upper=raw[0] / total, lower=raw[1] / total, equal=raw[2] / total)
