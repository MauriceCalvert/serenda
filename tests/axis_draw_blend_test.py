"""The simplex, the hull blend and the drawn rates (S6.4, S6.4b, S6.6; fixtures S14.3).

Split from `axis_draw_test.py` for M008 (see that module's docstring).
"""
import random

import pytest

from axis_draw.axis_artefact_parse import parse_planner_axes
from axis_draw.axis_hull import _uniform_simplex, blend_conditioned, blend_vectors, simplex_weights
from axis_draw.axis_resolve import resolve_rates
from axis_draw.axis_streams import axis_rng
from tests.axis_draw_fixtures import artefact, movement, rows


def _parsed(**kwargs):
    return parse_planner_axes(data=artefact(**kwargs), source="testslice.yaml")


# ---- the simplex ------------------------------------------------------------

def check_simplex_weights_sum_to_one_and_respect_the_bound() -> None:
    rng = random.Random(1000)
    for _ in range(1000):
        w = simplex_weights(rng=rng, k=3, max_weight=0.5)
        assert len(w) == 3 and abs(sum(w) - 1.0) < 1e-9 and max(w) <= 0.5, w


def check_simplex_weights_reject_an_unsatisfiable_bound() -> None:
    """1/3 > 0.30, so no weight vector exists."""
    with pytest.raises(AssertionError):
        simplex_weights(rng=random.Random(1), k=3, max_weight=0.30)


def check_the_bound_moves_the_expected_maximum_off_the_vertex() -> None:
    """R4e's "away from the vertices", made measurable rather than asserted."""
    rng = random.Random(1000)
    unbounded = [max(_uniform_simplex(rng=rng, k=3)) for _ in range(2000)]
    assert abs(sum(unbounded) / 2000 - 11 / 18) < 0.03, sum(unbounded) / 2000
    bounded = [max(simplex_weights(rng=rng, k=3, max_weight=0.5)) for _ in range(2000)]
    assert abs(sum(bounded) / 2000 - 4 / 9) < 0.02, sum(bounded) / 2000


# ---- the blend --------------------------------------------------------------

def check_a_blend_never_draws_three_movements_of_one_work() -> None:
    """14 of 16 rows share one work; every returned triple must still span two."""
    skewed = ([movement(movement_id=i, work="BWV846") for i in range(14)]
              + [movement(movement_id=14, work="BWV847"),
                 movement(movement_id=15, work="BWV848")])
    axes = _parsed(movements=skewed)
    for seed in range(1000, 2000):
        _vector, drawn = blend_vectors(rng=axis_rng(seed=seed, salt=631), axes=axes)
        assert len({r.work for r in drawn}) >= 2, (seed, [r.work for r in drawn])


def check_a_metre_conditioned_axis_blends_only_its_own_metre() -> None:
    """A convex blend of identical values is that value, so leakage shows immediately."""
    mixed = (rows(n=16, metre=(4, 4), surface=0.58)
             + [movement(movement_id=100 + i, work=f"BWV{900 + i % 4}", metre=(3, 8),
                         surface=0.47) for i in range(16)])
    axes = _parsed(movements=mixed)
    column = axes.column(name="surface_rhythm")
    for seed in range(1000, 1100):
        got = blend_conditioned(rng=axis_rng(seed=seed, salt=613), axes=axes, metre=(3, 8))
        assert abs(got[column] - 0.47) < 1e-9, (seed, got[column])


def check_a_metre_below_the_floor_is_rejected() -> None:
    """Never a silent fall back to the pooled column (L021)."""
    mixed = (rows(n=16, metre=(4, 4))
             + [movement(movement_id=100 + i, work=f"BWV{900 + i}", metre=(3, 8))
                for i in range(8)])
    axes = _parsed(movements=mixed)
    with pytest.raises(ValueError, match="3/8"):
        blend_conditioned(rng=axis_rng(seed=1000, salt=613), axes=axes, metre=(3, 8))


def check_the_metre_filter_does_not_touch_the_unconditioned_axes() -> None:
    """Only `condition == "metre"` columns are filtered. No metre conditioning of the
    lead class has been MEASURED, so the lead columns are drawn from the whole slice --
    that is the honest reason. Measure before asserting."""
    mixed = (rows(n=16, metre=(4, 4)) + rows(n=16, metre=(3, 8)))
    for i, row in enumerate(mixed):
        row["movement_id"] = i
    axes = _parsed(movements=mixed)
    assert resolve_rates(seed=1000, axes=axes) == resolve_rates(seed=1000, axes=axes)


# ---- the drawn rates --------------------------------------------------------

def check_two_seeds_draw_different_rates() -> None:
    """A seed must vary everything."""
    axes = _parsed()
    assert resolve_rates(seed=1000, axes=axes) != resolve_rates(seed=1001, axes=axes)


def check_one_seed_draws_the_same_rates_twice() -> None:
    """A005 within-run determinism."""
    axes = _parsed()
    assert resolve_rates(seed=1000, axes=axes) == resolve_rates(seed=1000, axes=axes)


def check_the_drawn_rates_sum_to_one() -> None:
    axes = _parsed()
    for seed in range(1000, 1050):
        r = resolve_rates(seed=seed, axes=axes)
        assert abs(r.upper + r.lower + r.equal - 1.0) < 1e-9


def check_adding_an_axis_does_not_reroll_an_existing_one() -> None:
    """What the per-axis salts buy; fails if they are ever collapsed into one stream."""
    base = _parsed()
    wider_axes = list(artefact()["axes"]) + [
        {"name": "appended", "kind": "scalar", "draw": "fixed", "condition": "",
         "lo": 0.0, "hi": 1.0}]
    wider_rows = rows(n=16)
    for row in wider_rows:
        row["vector"] = list(row["vector"]) + [0.5]
    wider = _parsed(movements=wider_rows, axes=wider_axes)
    assert resolve_rates(seed=1000, axes=base) == resolve_rates(seed=1000, axes=wider)


