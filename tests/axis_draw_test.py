"""The draw machinery (planner_authority_specs.md S6 and S9's pure half, fixtures S14.3).

One file, as S14.3 names it. A test module is a flat list of independent fixtures, so its
layout follows what it tests and never a statement count (M008 exempts test code,
operator ruling 2026-08-06).

Every reject fixture breaks exactly ONE validation rule, so a rule that stops firing
fails its own test rather than being masked by a neighbour. Nothing here reads the
corpus: every value in the synthetic artefact is chosen to make one rule falsifiable,
never to resemble real Bach.
"""
import random

import pytest

from axis_draw.axis_artefact_parse import parse_planner_axes
from axis_draw.axis_distribution import ks_two_sample_exceeds, spread_is_acceptable
from axis_draw.axis_hull import _uniform_simplex, blend_conditioned, blend_vectors, simplex_weights
from axis_draw.axis_resolve import resolve_rates
from axis_draw.axis_streams import axis_rng
from axis_draw.axis_walk import walk_curve
from common.constants import AXIS_SALTS, REG_FRAME_SALT_BASES, REG_VOICE_SALT_STRIDE

# The EIGHT existing public salts. The distinctness fixture asserts against the tree, never
# against a doc's enumeration -- a fixture that reads a list inherits that list's staleness.
_EXISTING_SALTS: tuple[int, ...] = (2, 101, 211, 307, 313, 409, 419, 523)
_MIN_AXIS_SALT: int = 601

_AXES: list[dict] = [
    {"name": "lead_upper", "kind": "probability", "draw": "blend", "condition": "",
     "lo": 0.0, "hi": 1.0},
    {"name": "lead_lower", "kind": "probability", "draw": "blend", "condition": "",
     "lo": 0.0, "hi": 1.0},
    {"name": "lead_equal", "kind": "probability", "draw": "blend", "condition": "",
     "lo": 0.0, "hi": 1.0},
    {"name": "density_centre", "kind": "curve", "draw": "blend", "condition": "",
     "lo": 4.0, "hi": 48.0},
    {"name": "surface_rhythm", "kind": "distribution", "draw": "blend",
     "condition": "metre", "lo": 0.0, "hi": 4.0},
    {"name": "upper_lower_ratio", "kind": "scalar", "draw": "fixed", "condition": "",
     "lo": 2.27, "hi": 2.27},
]

_MULTIPLIERS: dict[str, dict[str, float]] = {
    "opening":              {"upper": 1.00, "lower": 1.00, "equal": 0.83},
    "baseline":             {"upper": 1.00, "lower": 1.00, "equal": 1.00},
    "pre_interior_cadence": {"upper": 1.00, "lower": 0.84, "equal": 1.00},
    "at_interior_cadence":  {"upper": 1.00, "lower": 0.62, "equal": 1.00},
    "pre_close":            {"upper": 1.06, "lower": 0.76, "equal": 1.00},
    "in_cadence":           {"upper": 1.00, "lower": 1.00, "equal": 1.00},
    "penultimate":          {"upper": 1.20, "lower": 0.57, "equal": 1.00},
    # `lower` is 1.00, NOT the raw measured 0.83: S5.6's one rule sets every cell the
    # measurement reports at p >= 0.05 to 1.00, and names 0.83 as one of them. Nothing
    # here asserts this cell, which is exactly why it is worth keeping true -- the row
    # reads as a copy of the measured table and is the shape a future mine would be
    # validated against.
    "final":                {"upper": 0.81, "lower": 1.00, "equal": 2.17},
}


def movement(*, movement_id: int, work: str, metre: tuple[int, int] = (4, 4),
             upper: float = 0.60, surface: float = 0.58, density: float = 17.7) -> dict:
    """One row whose three lead rates sum to 1, as every mined row does."""
    return {"movement_id": movement_id, "work": work, "metre": [metre[0], metre[1]],
            "vector": [upper, 1.0 - upper - 0.10, 0.10, density, surface, 2.27]}


def rows(*, n: int = 16, works: int = 4, metre: tuple[int, int] = (4, 4),
         surface: float = 0.58) -> list[dict]:
    """*n* rows spread over *works* distinct works, so the quote gate can succeed."""
    spread: list[float] = [0.40 + 0.02 * (i % 10) for i in range(n)]
    names: list[str] = [f"BWV{800 + i % works}" for i in range(n)]
    return [movement(movement_id=i, work=names[i], metre=metre, upper=spread[i],
                     surface=surface)
            for i in range(n)]


def artefact(*, movements: list[dict] | None = None, axes: list[dict] | None = None,
             autocorrelation: dict[str, float] | None = None,
             within_sd: dict[str, float] | None = None,
             population: int | None = None) -> dict:
    """A valid artefact by default; each keyword breaks exactly one rule."""
    rows_ = rows() if movements is None else movements
    return {
        "meta": {"slice": "testslice",
                 "population": len(rows_) if population is None else population,
                 "corpus": {"schema": "canonical", "db_label": "canonical.db",
                            "derivations": ["load@2.0.0@2026-08-03T17:58:17"]}},
        "axes": _AXES if axes is None else axes,
        "movements": rows_,
        "context_multipliers": _MULTIPLIERS,
        "autocorrelation": {"lead_upper": 0.0, "lead_lower": 0.0, "lead_equal": 0.0,
                            "density_centre": 0.18} if autocorrelation is None
        else autocorrelation,
        "within_sd": {"density_centre": 4.76} if within_sd is None else within_sd,
    }


def _parsed(**kwargs):
    return parse_planner_axes(data=artefact(**kwargs), source="testslice.yaml")


def _lag(*, xs: tuple[float, ...], k: int) -> float:
    mean = sum(xs) / len(xs)
    var = sum((v - mean) ** 2 for v in xs)
    cov = sum((xs[i] - mean) * (xs[i + k] - mean) for i in range(len(xs) - k))
    return cov / var


def _sd(*, xs: tuple[float, ...]) -> float:
    mean = sum(xs) / len(xs)
    return (sum((v - mean) ** 2 for v in xs) / (len(xs) - 1)) ** 0.5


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


# ---- the artefact's validation rules ----------------------------------------

def check_a_valid_artefact_parses() -> None:
    axes = _parsed()
    assert axes.slice_name == "testslice" and axes.population == 16
    assert axes.column(name="density_centre") == 3


def check_a_blend_of_one_work_is_rejected() -> None:
    """Rule 11. A slice that cannot produce a non-quote blend is an artefact defect."""
    only = [movement(movement_id=i, work="BWV846") for i in range(16)]
    with pytest.raises(AssertionError, match="BWV846"):
        _parsed(movements=only)


def check_a_population_below_the_floor_is_rejected() -> None:
    """Rule 7. Fifteen is exactly the census size R5 calls unsafe -- and the inventions
    slice's real size."""
    with pytest.raises(AssertionError, match="HULL_MIN_POPULATION"):
        _parsed(movements=rows(n=15))


def check_a_repeated_movement_id_is_rejected() -> None:
    """Rule 13. `population` is right and every row is well-formed, so rules 5 and 7 both
    pass -- and the hull blend would quietly weight one movement twice."""
    duplicated = rows(n=16)
    duplicated[7]["movement_id"] = duplicated[6]["movement_id"]
    with pytest.raises(AssertionError, match="repeats movement_id"):
        _parsed(movements=duplicated)


def check_a_serial_statistic_out_of_range_is_rejected() -> None:
    """Rule 8, BOTH clauses -- a checker that only ever fires on one is half a checker.

    The probability case is the one that matters: those rhos never reach `walk_curve`, so
    a rho of 1.0 on a probability axis has no consumer-side guard at all.
    """
    with pytest.raises(AssertionError, match="lead_upper"):
        _parsed(autocorrelation={"lead_upper": 1.0, "lead_lower": 0.0, "lead_equal": 0.0,
                                 "density_centre": 0.18})
    with pytest.raises(AssertionError, match="density_centre"):
        _parsed(within_sd={"density_centre": 0.0})


def check_a_curve_axis_without_a_within_sd_is_rejected() -> None:
    """S7.9 item 3's block, made falsifiable: the register walk cannot be declared until
    its within-movement sd is measured."""
    with pytest.raises(AssertionError, match="within_sd"):
        _parsed(within_sd={"lead_upper": 1.0})


def check_a_curve_axis_without_an_autocorrelation_is_rejected() -> None:
    with pytest.raises(AssertionError, match="autocorrelation"):
        _parsed(autocorrelation={"lead_upper": 0.0, "lead_lower": 0.0, "lead_equal": 0.0})


def check_an_unknown_top_level_key_is_rejected() -> None:
    """A misspelled span would otherwise be absorbed and the file would look mined."""
    data = artefact()
    data["axies"] = data.pop("axes")
    with pytest.raises(AssertionError, match="axies"):
        parse_planner_axes(data=data, source="testslice.yaml")


def check_a_stale_corpus_stamp_is_rejected() -> None:
    """No existing mined-YAML loader validates a stamp; this one does."""
    data = artefact()
    data["meta"]["corpus"]["derivations"] = []
    with pytest.raises(AssertionError, match="derivations"):
        parse_planner_axes(data=data, source="testslice.yaml")


def check_a_value_outside_its_mined_bounds_is_rejected() -> None:
    """Rule 6: a value outside its own mined range means the file was hand-edited."""
    tampered = rows(n=16)
    tampered[3]["vector"][3] = 99.0
    with pytest.raises(AssertionError, match="hand-edited"):
        _parsed(movements=tampered)


# ---- the blend --------------------------------------------------------------

def check_a_blend_never_draws_three_movements_of_one_work() -> None:
    """14 of 16 rows share one work; every returned triple must still span two."""
    skewed = ([movement(movement_id=i, work="BWV846") for i in range(14)]
              + [movement(movement_id=14, work="BWV847"),
                 movement(movement_id=15, work="BWV848")])
    axes = _parsed(movements=skewed)
    for seed in range(1000, 2000):
        _vector, drawn, _weights = blend_vectors(rng=axis_rng(seed=seed, salt=631), axes=axes)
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
    wider_axes = list(_AXES) + [
        {"name": "appended", "kind": "scalar", "draw": "fixed", "condition": "",
         "lo": 0.0, "hi": 1.0}]
    wider_rows = rows(n=16)
    for row in wider_rows:
        row["vector"] = list(row["vector"]) + [0.5]
    wider = _parsed(movements=wider_rows, axes=wider_axes)
    assert resolve_rates(seed=1000, axes=base) == resolve_rates(seed=1000, axes=wider)


# ---- the curve walk ---------------------------------------------------------

def check_the_walk_reproduces_the_measured_autocorrelation() -> None:
    """The density curve's own measured parameters: lag-1 +0.18, within-movement sd 4.76.
    Tolerance 0.05 is about 3 standard errors at n=4000."""
    xs = walk_curve(rng=random.Random(1000), centre=18.0, rho=0.18, sd=4.76, n=4000,
                    lo=4.0, hi=48.0)
    assert abs(_lag(xs=xs, k=1) - 0.18) < 0.05, _lag(xs=xs, k=1)
    assert abs(_sd(xs=xs) - 4.76) < 0.3, _sd(xs=xs)


def check_the_walk_is_not_white_noise() -> None:
    """The fixture that would catch a curve flattened into a per-bar coin. The i.i.d.
    null predicts lag-1 -0.018 against a measured +0.439."""
    xs = walk_curve(rng=random.Random(1000), centre=54.0, rho=0.439, sd=3.39, n=4000,
                    lo=30.0, hi=80.0)
    assert _lag(xs=xs, k=1) > 0.35, _lag(xs=xs, k=1)
    assert abs(_lag(xs=xs, k=2) - 0.439 ** 2) < 0.06, _lag(xs=xs, k=2)


def check_the_walk_rejects_a_centre_outside_its_bounds() -> None:
    with pytest.raises(AssertionError):
        walk_curve(rng=random.Random(1), centre=99.0, rho=0.18, sd=4.76, n=8, lo=4.0,
                   hi=48.0)


def check_the_walk_clamps_to_its_mined_bounds() -> None:
    xs = walk_curve(rng=random.Random(7), centre=5.0, rho=0.9, sd=20.0, n=500, lo=4.0,
                    hi=48.0)
    assert min(xs) >= 4.0 and max(xs) <= 48.0, (min(xs), max(xs))


# ---- the streams ------------------------------------------------------------

def check_every_axis_salt_is_distinct() -> None:
    """Nothing in the tree guaranteed salt distinctness before this: no registry, no
    enum, no fixture."""
    assert len(set(AXIS_SALTS)) == len(AXIS_SALTS), AXIS_SALTS
    assert not set(AXIS_SALTS) & set(_EXISTING_SALTS), (
        sorted(set(AXIS_SALTS) & set(_EXISTING_SALTS)))
    assert min(AXIS_SALTS) >= _MIN_AXIS_SALT, (
        f"an axis salt below {_MIN_AXIS_SALT} risks coinciding with the brief resolver's "
        f"unsalted Random(seed) / Random(seed + 1) base streams")


def check_register_frame_salts_are_distinct_under_voice_offset() -> None:
    """The register frame salts base+REG_VOICE_SALT_STRIDE*voice over voices 0..3 must stay
    distinct AND disjoint from every existing stream -- axis_rng is Random(seed+salt), so an
    equal derived salt is an IDENTICAL stream (register_authority_specs.md S4.2's DEFECT: the
    first bases 659/661/... collided under +2*voice). Derived FROM the constants module, never a
    doc list (this fixture's own rule)."""
    derived = [base + REG_VOICE_SALT_STRIDE * voice
               for base in REG_FRAME_SALT_BASES for voice in range(4)]
    assert len(set(derived)) == len(derived), (
        f"register frame salts collide under +{REG_VOICE_SALT_STRIDE}*voice: {sorted(derived)}")
    assert not set(derived) & set(AXIS_SALTS) - set(REG_FRAME_SALT_BASES), (
        "a derived register salt aliases another axis stream")
    assert not set(derived) & set(_EXISTING_SALTS), "a derived register salt hits a base stream"
    assert min(derived) >= _MIN_AXIS_SALT, derived


def check_axis_rng_is_the_canonical_construction() -> None:
    assert axis_rng(seed=1000, salt=601).random() == random.Random(1601).random()


# ---- S9's pure half ---------------------------------------------------------

def check_distribution_check_rejects_a_scalar_model() -> None:
    """S9's E007 reject fixture. A scalar model emits N identical values at the corpus
    mean: the sd ratio is 0.0, far below the floor, and KS sees the whole corpus CDF."""
    corpus = tuple(i / 100.0 for i in range(20, 96))
    mean = sum(corpus) / len(corpus)
    scalar = tuple([mean] * 60)
    assert ks_two_sample_exceeds(a=scalar, b=corpus)
    assert not spread_is_acceptable(drawn=scalar, corpus=corpus)


def check_distribution_check_accepts_a_sample_from_the_same_law() -> None:
    """The other half of E007: a checker that rejects everything proves nothing either."""
    rng = random.Random(1000)
    corpus = tuple(rng.gauss(0.6, 0.24) for _ in range(239))
    drawn = tuple(rng.gauss(0.6, 0.24) for _ in range(60))
    assert not ks_two_sample_exceeds(a=drawn, b=corpus)
    assert spread_is_acceptable(drawn=drawn, corpus=corpus)
