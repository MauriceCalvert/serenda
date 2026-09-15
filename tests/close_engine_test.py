"""The close engine's drawn length (planner_authority_specs.md S5.3, fixtures S14.2).

The bar-context resolver and the multiplier application (S5.5-S5.7) were refused 2026-09-15
with the rhythm plan (planner_authority_rejected.md S9), and their fixtures went with them.
What remains is the close LENGTH, drawn from the promoted corpus-wide close shape.
"""
import inspect
import statistics

import pytest

from close.close_length import plan_close_length
from close.close_shape import load_close_shape, parse_close_shape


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

    `parse_close_shape` is the one reader of the corpus-wide CDF (S5.3).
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
