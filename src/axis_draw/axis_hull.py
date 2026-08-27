"""The hull blend (R5, R4e): stay INSIDE the hull of real Bach, never on a point of it.

One rate carries no identity; a vector of a dozen parameters taken from one movement is
that movement's fingerprint. So the piece's vector is a convex blend of `k` randomly
chosen movements' vectors, with the maximum weight BOUNDED -- the bound is what makes
"inside the hull" mean away from the vertices: uniform simplex weights over k = 3 give
an expected maximum weight of about 0.61, which is a point on a face near a vertex.
"""
import random

from axis_draw.axis_artefact import MovementRow, PlannerAxes
from axis_draw.axis_quote import quote_free_sample
from common.constants import HULL_BLEND_K, HULL_MIN_POPULATION

_HULL_MAX_WEIGHT: float = 0.50
_WEIGHT_MAX_ATTEMPTS: int = 64


def _uniform_simplex(*, rng: random.Random, k: int) -> tuple[float, ...]:
    """The UNBOUNDED uniform-simplex construction: k weights summing to 1 by construction.

    Named and exposed so S14.3's fixture can measure the unbounded expected maximum --
    `simplex_weights` asserts `max_weight < 1.0` and cannot be called unbounded.
    """
    cuts = sorted(rng.random() for _ in range(k - 1))
    edges = [0.0] + cuts + [1.0]
    return tuple(edges[i + 1] - edges[i] for i in range(k))


def simplex_weights(*, rng: random.Random, k: int, max_weight: float) -> tuple[float, ...]:
    """Uniform simplex weights with `max(w) <= max_weight`, by rejection.

    The cost is known: for k = 3 and a bound of 0.5, exactly one weight can exceed the
    bound and P(w_i > 0.5) = (1 - 0.5) ** (k - 1) = 0.25, so P(accept) = 1 - 3 * 0.25 =
    0.25. Four attempts expected; at 64 the exhaustion probability is 0.75 ** 64, ~1e-8.
    """
    assert k >= HULL_BLEND_K, f"k must be at least {HULL_BLEND_K} (R4e), got {k}"
    assert 1.0 / k <= max_weight < 1.0, (
        f"max_weight {max_weight} is unsatisfiable for k={k}: every weight vector has a "
        f"maximum of at least 1/k = {1.0 / k:.4f}")
    for _attempt in range(_WEIGHT_MAX_ATTEMPTS):
        weights = _uniform_simplex(rng=rng, k=k)
        if max(weights) <= max_weight:
            return weights
    assert False, (
        f"no simplex weight vector with max <= {max_weight} for k={k} in "
        f"{_WEIGHT_MAX_ATTEMPTS} attempts")


def blend_vectors(
    *, rng: random.Random, axes: PlannerAxes, k: int = HULL_BLEND_K
) -> tuple[tuple[float, ...], tuple[MovementRow, ...], tuple[float, ...]]:
    """The piece's blended parameter vector, its source rows, and the simplex weights.

    Returns `(vector, rows, weights)` -- the weights were a discarded local until the
    register authority (register_authority_specs.md S12.2 B.1, E002): the register frame
    reuses this hull point (the same rows AND weights) on the register parameters of the
    same movements, and reads `rows[argmax(weights)]` for its categorical shape draw. The
    two prior unpack sites (`resolve_blend` passthrough, `resolve_rates`) take the third
    element and ignore it; `blend_conditioned` is a separate path and is untouched. `rows`
    are stated in the trace (D003).
    """
    rows = quote_free_sample(rng=rng, axes=axes, k=k)
    weights = simplex_weights(rng=rng, k=k, max_weight=_HULL_MAX_WEIGHT)
    vector = _combine(rows=rows, weights=weights, axes=axes, k=k)
    for value, decl in zip(vector, axes.axes):
        assert decl.lo <= value <= decl.hi, (
            f"{axes.slice_name}: blended {decl.name}={value} outside [{decl.lo}, "
            f"{decl.hi}]; a convex blend of in-bounds values is in bounds, so the "
            f"artefact is corrupt")
    return (vector, rows, weights)


def _combine(*, rows: tuple[MovementRow, ...], weights: tuple[float, ...],
             axes: PlannerAxes, k: int) -> tuple[float, ...]:
    """Blend only the `draw == "blend"` columns; the rest take row 0 verbatim.

    A "fixed" column carries the same constant in every row, so row 0 IS the value;
    "quantile" and `condition: metre` columns are drawn by their own routes and the
    blended position is never read. Without this, `draw` would be documentation.
    """
    return tuple(
        sum(weights[j] * rows[j].vector[i] for j in range(k))
        if axes.axes[i].draw == "blend" else rows[0].vector[i]
        for i in range(len(axes.axes)))


def blend_conditioned(*, rng: random.Random, axes: PlannerAxes, metre: tuple[int, int],
                      k: int = HULL_BLEND_K) -> tuple[float, ...]:
    """The blend restricted to one metre (S6.4b).

    Surface rhythm is measured per metre and only per metre; blending across metres would
    average a 3/8 movement into a 2/2 one. Metre is a SCALAR axis fixed per piece before
    any draw, so the conditioning is a filter and not a second model.
    """
    subset = tuple(r for r in axes.movements if r.metre == metre)
    if len(subset) < HULL_MIN_POPULATION:
        available = sorted({r.metre for r in axes.movements})
        raise ValueError(
            f"{axes.slice_name} has {len(subset)} movements in metre {metre[0]}/{metre[1]}, "
            f"below HULL_MIN_POPULATION ({HULL_MIN_POPULATION}); metres present: "
            f"{[f'{n}/{d}' for n, d in available]}. There is no fall back to the pooled "
            f"column -- a metre the slice does not carry at the floor is not composable")
    filtered = PlannerAxes(
        slice_name=axes.slice_name, population=len(subset), corpus=axes.corpus,
        axes=axes.axes, movements=subset,
        context_multipliers=axes.context_multipliers,
        autocorrelation=axes.autocorrelation, within_sd=axes.within_sd)
    rows = quote_free_sample(rng=rng, axes=filtered, k=k)
    weights = simplex_weights(rng=rng, k=k, max_weight=_HULL_MAX_WEIGHT)
    return _combine(rows=rows, weights=weights, axes=filtered, k=k)
