"""The artefact's validation rules, the RNG streams, and S9's pure half.

S6 / S14.3. The blend and the curve walk are `axis_draw_blend_test.py` and
`axis_draw_walk_test.py` -- S14.3 names one file, but the 29 fixtures come to 143
statements against M008's cap of 80, and S2.4 decomposes a manifest to respect it.

Every reject fixture breaks exactly ONE validation rule, so a rule that stops firing
fails its own test rather than being masked by a neighbour. The synthetic artefact lives
in tests.axis_draw_fixtures (lifted for M008).
"""
import random

import pytest

from axis_draw.axis_artefact_parse import parse_planner_axes
from axis_draw.axis_distribution import ks_two_sample_exceeds, spread_is_acceptable
from axis_draw.axis_streams import axis_rng
from common.constants import AXIS_SALTS
from tests.axis_draw_fixtures import artefact, movement, rows

# The EIGHT existing public salts. The distinctness fixture asserts against the tree, never
# against a doc's enumeration -- a fixture that reads a list inherits that list's staleness.
_EXISTING_SALTS: tuple[int, ...] = (2, 101, 211, 307, 313, 409, 419, 523)
_MIN_AXIS_SALT: int = 601


def _parsed(**kwargs):
    return parse_planner_axes(data=artefact(**kwargs), source="testslice.yaml")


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
