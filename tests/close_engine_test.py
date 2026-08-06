"""The close engine's PURE half (planner_authority_specs.md S5.5-S5.7, fixtures S14.2).

Only the fixtures that need no `data/grammars/close_shape.yaml`: the bar-context resolver
is arithmetic over `(bar, total_bars, ClosePlan)` and the multiplier application is
arithmetic over three dimensionless probabilities. The length fixtures (S14.2's first
three) and the append fixtures need the mined close shape. Its LENGTH half now exists (433
movements, #0283 resolved 2026-08-06), but the staged artefact carries no `dominant_upper`
span, so `parse_close_shape` refuses it and `data/grammars/close_shape.yaml` is still
absent. Those fixtures stay out until that second measurement is authored -- absent rather
than approximated, because a fixture built against a made-up CDF asserts the fixture and
not the corpus.

`_AXES` is built from the dataclasses directly rather than parsed from a synthetic
artefact: `contextual_rates` reads only `slice_name` and `context_multipliers`, and the
artefact's own validation rules are `axis_draw_test`'s subject, not this file's. The rows
are S5.6's table verbatim, every non-significant cell at 1.00 as that section rules.
"""
import inspect
import statistics

import pytest

from axis_draw.axis_artefact import (ClassMultiplier, CorpusStampFields, PlannerAxes)
from axis_draw.axis_resolve import DrawnRates
from close.close_context import resolve_bar_context
from close.close_length import ClosePlan, plan_close_length
from close.close_shape import load_close_shape, parse_close_shape
from common.constants import (BAR_CONTEXTS, CLOSE_LEAD_IN_BARS, CLOSE_LENGTH_MAX,
                              RATE_SUM_TOLERANCE)
from planner.rhythm_plan_context import contextual_rates

# S5.6 verbatim. `in_cadence` is all 1.00 because it is UNMEASURED, and every cell the
# measurement reports at p >= 0.05 is 1.00 by that section's one rule -- including the
# final bar's `lower` 0.83, which renormalisation then redistributes across.
_MULTIPLIERS: dict[str, ClassMultiplier] = {
    "opening":              ClassMultiplier(upper=1.00, lower=1.00, equal=0.83),
    "baseline":             ClassMultiplier(upper=1.00, lower=1.00, equal=1.00),
    "pre_interior_cadence": ClassMultiplier(upper=1.00, lower=0.84, equal=1.00),
    "at_interior_cadence":  ClassMultiplier(upper=1.00, lower=0.62, equal=1.00),
    "pre_close":            ClassMultiplier(upper=1.06, lower=0.76, equal=1.00),
    "in_cadence":           ClassMultiplier(upper=1.00, lower=1.00, equal=1.00),
    "penultimate":          ClassMultiplier(upper=1.20, lower=0.57, equal=1.00),
    "final":                ClassMultiplier(upper=0.81, lower=1.00, equal=2.17),
}
_AXES: PlannerAxes = PlannerAxes(
    slice_name="testslice", population=239,
    corpus=CorpusStampFields(schema="canonical", db_label="canonical.db",
                             derivations=("load@2.0.0@2026-08-03T17:58:17",)),
    axes=(), movements=(), context_multipliers=_MULTIPLIERS,
    autocorrelation={}, within_sd={})
_NO_INTERIOR: frozenset[int] = frozenset()


def _close(*, bars: int) -> ClosePlan:
    return ClosePlan(bars=bars, lead_in_bars=CLOSE_LEAD_IN_BARS)


# ---- the drawn length, against the PROMOTED artefact -------------------------
#
# These three read `data/grammars/close_shape.yaml` itself rather than a hand-built CDF.
# That is the point: the statistics they assert are the mined population's, so a fixture
# carrying its own invented CDF would assert the fixture. `parse_close_shape` re-checks
# every figure at load, so these fail if the file is re-mined against a different
# population -- which is exactly what they exist to catch (#0283).

_MASS_AT_ONE: float = 0.6236        # 270 of 433; the ONE-bar close is the common case
_MEDIAN: int = 1
_MAX: int = 15                      # rests on a single movement (0.9977@6 -> 1.0@15)


def _shape_file(*, cdf: list[list[float]]) -> dict:
    """A close-shape mapping with *cdf* substituted and every other span well-formed."""
    return {
        "population": 433,
        "corpus": {"schema": "canonical", "db_label": "canonical.db",
                   "derivations": ["load@2.0.0@2026-08-03T17:58:17"]},
        "length_cdf": cdf,
        "dominant_upper": [["fifth", 0.6], ["unison_octave", 0.4]],
    }


def check_close_length_reproduces_the_corpus_median() -> None:
    """1000 draws must reproduce the mined distribution, not merely stay in range."""
    shape = load_close_shape()
    drawn: list[int] = [plan_close_length(seed=s, shape=shape).bars
                        for s in range(1000, 2000)]
    assert statistics.median(drawn) == _MEDIAN, statistics.median(drawn)
    share_at_one: float = drawn.count(1) / len(drawn)
    assert abs(share_at_one - _MASS_AT_ONE) < 0.05, share_at_one
    assert max(drawn) <= _MAX, max(drawn)
    assert min(drawn) >= 1, min(drawn)


def check_close_length_is_not_a_proportion() -> None:
    """Conditioned on NOTHING -- and the structural form of that claim is the stronger
    one: `plan_close_length` has no parameter through which a piece length could reach
    it, so a proportional reserve is not merely unmeasured, it is unexpressible.

    The measured rho = -0.859 of close-as-share against total bars is an ARTEFACT and is
    NOT the kill: the divisor sits on both sides, so it is forced negative whether or not
    a relationship exists, and a shuffle null puts the observed value inside itself. The
    kill is independence -- rho = -0.044, p = 0.365 against total bars.
    """
    params = set(inspect.signature(plan_close_length).parameters)
    assert params == {"seed", "shape"}, params
    shape = load_close_shape()
    # Two "pieces" differing four-fold in length can only be the same call.
    assert (plan_close_length(seed=1000, shape=shape).bars
            == plan_close_length(seed=1000, shape=shape).bars)


def check_close_length_cdf_missing_the_mass_at_one_is_rejected() -> None:
    """The file's own falsifiability gate, named by the statistic it failed.

    `parse_close_shape`, never `load_planner_axes`: the CDF is not in the per-slice
    artefact and that loader never sees it (S10.2).
    """
    with pytest.raises(AssertionError, match="mass at 1"):
        parse_close_shape(data=_shape_file(cdf=[[1, 0.10], [15, 1.0]]),
                          source="close_shape.yaml")


def check_a_cdf_over_the_wrong_span_is_rejected() -> None:
    """The span gate fires before the masses do, so a re-mine that changed the ceiling is
    rejected on the ceiling rather than misreported as a mass failure."""
    with pytest.raises(AssertionError, match="close length spans"):
        parse_close_shape(data=_shape_file(cdf=[[1, _MASS_AT_ONE], [22, 1.0]]),
                          source="close_shape.yaml")


# ---- the resolver is anchored to the END ------------------------------------


def check_the_contexts_are_anchored_to_the_end_not_to_the_close() -> None:
    """THE load-bearing fixture. The drawn close length changes none of it: every
    multiplier lands at the distance from the end at which it was measured. A
    close-anchored resolver fails this at `close_bars = 4`."""
    for close_bars in (1, 2, 4):
        got = [resolve_bar_context(bar=b, total_bars=32, close=_close(bars=close_bars),
                                   interior_cadence_bars=_NO_INTERIOR)
               for b in range(25, 33)]
        assert got == ["baseline", "baseline", "baseline",
                       "pre_close", "pre_close", "pre_close",
                       "penultimate", "final"], close_bars


def check_a_long_close_reaches_the_unmeasured_band() -> None:
    """`close_start = 32 - 8 + 1 = 25`, so bars 25-27 are at `d = 7, 6, 5` AND inside the
    departure -- the only way into the unmeasured band."""
    close = _close(bars=8)
    for bar in (25, 26, 27):
        assert resolve_bar_context(bar=bar, total_bars=32, close=close,
                                   interior_cadence_bars=_NO_INTERIOR) == "in_cadence", bar
    assert resolve_bar_context(bar=24, total_bars=32, close=close,
                               interior_cadence_bars=_NO_INTERIOR) == "baseline"
    row = _AXES.context_multipliers["in_cadence"]
    assert (row.upper, row.lower, row.equal) == (1.0, 1.0, 1.0), (
        "the unmeasured band must behave as the baseline BY DECLARATION")


def check_pre_close_never_reaches_the_unmeasured_distance() -> None:
    """The falsifiable form of "at 5-8 bars out there is nothing". It fails for any
    resolver that anchors the band to `close_start`."""
    for close_bars in range(1, CLOSE_LENGTH_MAX + 1):
        close = _close(bars=close_bars)
        for bar in range(1, 41):
            context = resolve_bar_context(bar=bar, total_bars=40, close=close,
                                          interior_cadence_bars=_NO_INTERIOR)
            assert not (40 - bar >= 5 and context == "pre_close"), (close_bars, bar)


def check_opening_never_wins_over_the_close() -> None:
    """Bar 4 of an 8-bar piece is `d = 4` and also inside the opening band; rule 3
    outranks rule 7."""
    assert resolve_bar_context(bar=4, total_bars=8, close=_close(bars=2),
                               interior_cadence_bars=_NO_INTERIOR) == "pre_close"


def check_a_bar_outside_the_piece_is_rejected() -> None:
    """The resolver walks the plan's own 1-based bars and asserts it."""
    for bar in (0, 33):
        with pytest.raises(AssertionError, match="outside a piece"):
            resolve_bar_context(bar=bar, total_bars=32, close=_close(bars=2),
                                interior_cadence_bars=_NO_INTERIOR)


def check_an_interior_cadence_claims_its_bar_and_the_two_before_it() -> None:
    """Rows 5 and 6, which a `continuous=True` genre never reaches because D017 leaves
    the set empty."""
    interior: frozenset[int] = frozenset({20})
    resolved = {b: resolve_bar_context(bar=b, total_bars=40, close=_close(bars=2),
                                       interior_cadence_bars=interior)
                for b in (17, 18, 19, 20)}
    assert resolved == {17: "baseline", 18: "pre_interior_cadence",
                        19: "pre_interior_cadence", 20: "at_interior_cadence"}


def check_harmonic_function_is_not_a_context() -> None:
    """`P(class | tonic/predominant/dominant)` is REFUTED -- every dominant contrast is
    flat within movement, median delta exactly 0.0000. The refutation is structural, and
    this fixture is what stops it being re-added."""
    for name in BAR_CONTEXTS:
        assert not any(word in name for word in ("tonic", "predominant", "dominant")), name
    params = set(inspect.signature(resolve_bar_context).parameters)
    assert params == {"bar", "total_bars", "close", "interior_cadence_bars"}, params


# ---- the multipliers apply to the piece's OWN rates --------------------------


def check_multipliers_renormalise_to_one() -> None:
    base = DrawnRates(upper=0.61, lower=0.29, equal=0.10)
    for context in sorted(BAR_CONTEXTS):
        got = contextual_rates(base=base, context=context, axes=_AXES)
        total = got.upper + got.lower + got.equal
        assert abs(total - 1.0) < RATE_SUM_TOLERANCE, (context, total)
        assert min(got.upper, got.lower, got.equal) >= 0.0, context


def check_the_final_bar_more_than_doubles_the_equal_rate() -> None:
    """The 2.17 multiplier must survive renormalisation as an INCREASE, and the upper
    voice must fall -- the two voices interlocking at the final bar at more than twice the
    piece's own rate (S5.8)."""
    base = DrawnRates(upper=0.61, lower=0.29, equal=0.10)
    row = _AXES.context_multipliers["final"]
    renormaliser: float = (base.upper * row.upper + base.lower * row.lower
                           + base.equal * row.equal)
    got = contextual_rates(base=base, context="final", axes=_AXES)
    assert got.equal > 2.0 * base.equal / renormaliser, got.equal
    assert got.upper < base.upper, got.upper


def check_a_context_outside_the_closed_set_is_rejected() -> None:
    """The context comes from `resolve_bar_context` and nowhere else."""
    with pytest.raises(AssertionError, match="not a bar context"):
        contextual_rates(base=DrawnRates(upper=0.61, lower=0.29, equal=0.10),
                         context="dominant", axes=_AXES)
