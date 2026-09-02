"""Tests for the mode-balance guard (operator ruling 2026-08-21).

The home mode must dominate; opposite-mode excursions are a strict minority
capped at Bach's measured ceiling (canonical.db, 15 inventions: MAX 0.44).
Every checker that asserts admissibility is paired with a fixture it MUST
reject, so the guard is falsifiable.
"""
import pytest

from collections import Counter

from imitative.imitative_journey import draw_route
from planner.journey_mode_balance import (
    MODE_EXCURSION_BAR_FRACTION_MAX,
    keeps_home_mode_dominant,
    non_home_mode_bar_fraction,
)

# A stand-in mined dwell (shape of data/mined/inventions/invention_journey.yaml): the draw is
# hermetic in the alphabet, so the tests do not read the mined file. Weights mirror the corpus
# order -- major led by V (same mode), minor by v (same mode), with the relative minor/major
# family as the opposite-mode excursions.
_DWELL: dict[str, dict[str, float]] = {
    "major": {"V": 0.245, "vi": 0.119, "ii": 0.070, "iii": 0.056, "IV": 0.043},
    "minor": {"v": 0.238, "VII": 0.150, "III": 0.107, "iv": 0.015},
}


# ---------------------------------------------------------------------------
# non_home_mode_bar_fraction
# ---------------------------------------------------------------------------

def check_same_mode_journey_is_zero() -> None:
    # Home major visiting only major areas (I -> V -> IV -> I): no mode change.
    frac = non_home_mode_bar_fraction(
        journey_labels=["I", "I", "V", "IV", "I"], home_mode="major",
    )
    assert frac == 0.0


def check_full_major_invention_journey_within_ceiling() -> None:
    # [I, I, V, vi, ii, I]: same-mode V leads, vi/ii are the minority.
    frac = non_home_mode_bar_fraction(
        journey_labels=["I", "I", "V", "vi", "ii", "I"], home_mode="major",
    )
    assert 0.25 <= frac <= MODE_EXCURSION_BAR_FRACTION_MAX


def check_dropping_same_mode_area_strands_home() -> None:
    # prize_C_7_21's defect: dropping V from [V, vi, ii] leaves [vi, ii] --
    # two back-to-back minor areas that put C major in the minority.
    frac = non_home_mode_bar_fraction(
        journey_labels=["I", "I", "vi", "ii", "I"], home_mode="major",
    )
    assert frac > MODE_EXCURSION_BAR_FRACTION_MAX


# ---------------------------------------------------------------------------
# keeps_home_mode_dominant -- admit the good, REJECT the bad (falsifiable)
# ---------------------------------------------------------------------------

def check_admits_full_and_same_mode_preserving_subsets() -> None:
    for labels in (
        ["I", "I", "V", "vi", "ii", "I"],   # full major invention journey
        ["I", "I", "V", "vi", "I"],          # keeps V (same mode) -> minority holds
        ["I", "I", "V", "ii", "I"],          # keeps V -> minority holds
    ):
        assert keeps_home_mode_dominant(journey_labels=labels, home_mode="major"), labels


def check_rejects_mode_minority_journey() -> None:
    # MUST reject: the home mode is not dominant.
    assert not keeps_home_mode_dominant(
        journey_labels=["I", "I", "vi", "ii", "I"], home_mode="major",
    )


def check_minor_home_journey_admitted() -> None:
    # Home minor [i, i, III, v, iv, i]: only III changes mode -> tiny minority.
    assert keeps_home_mode_dominant(
        journey_labels=["i", "i", "III", "v", "iv", "i"], home_mode="minor",
    )


# ---------------------------------------------------------------------------
# input validation
# ---------------------------------------------------------------------------

def check_unknown_label_rejected() -> None:
    with pytest.raises(AssertionError):
        non_home_mode_bar_fraction(journey_labels=["I", "Z9"], home_mode="major")


def check_unknown_home_mode_rejected() -> None:
    with pytest.raises(AssertionError):
        non_home_mode_bar_fraction(journey_labels=["I"], home_mode="lydian")


# ---------------------------------------------------------------------------
# draw_route -- the dwell-weighted draw never strands the home mode
# ---------------------------------------------------------------------------

def check_draw_route_never_strands_home_mode_over_all_seeds() -> None:
    # Every seed, both modes: the drawn route must keep the home mode dominant --
    # the drawer only ever returns guard-passing routes, by construction.
    for home_mode, tonic, exposition in (
        ("major", "I", ["I", "I"]),
        ("minor", "i", ["i", "i"]),
    ):
        for seed in range(200):
            route = draw_route(
                dwell=_DWELL, home_mode=home_mode, exposition_labels=exposition,
                tonic=tonic, seed=seed, salt=2,
            )
            assert keeps_home_mode_dominant(
                journey_labels=route, home_mode=home_mode), (home_mode, seed, route)


def check_draw_route_throws_when_alphabet_admits_no_route() -> None:
    # A minor alphabet of only opposite-mode (major) areas: every route strands
    # the home mode -> throw, never fall back (L030).
    all_opposite: dict[str, dict[str, float]] = {
        "major": {"V": 0.5}, "minor": {"III": 0.4, "VII": 0.3, "IV": 0.3},
    }
    with pytest.raises(AssertionError):
        draw_route(
            dwell=all_opposite, home_mode="minor", exposition_labels=["i", "i"],
            tonic="i", seed=1, salt=2,
        )


def check_minor_draw_visits_relative_major_and_bVII_not_a_coin_flip() -> None:
    # The calibration goal: the relative major (III) and the natural bVII (VII) are
    # the corpus's chief minor excursions and must appear across seeds -- unlike the
    # retired [III, v, iv] list, where VII was absent and III a seed-lottery.
    seen: Counter = Counter()
    for seed in range(200):
        route = draw_route(
            dwell=_DWELL, home_mode="minor", exposition_labels=["i", "i"],
            tonic="i", seed=seed, salt=2,
        )
        seen.update(set(route))
    assert seen["III"] > 0 and seen["VII"] > 0, seen


def check_draw_route_is_deterministic_per_seed() -> None:
    # A005: the draw is a pure function of the seed.
    for seed in (0, 1, 42, 1000):
        first = draw_route(
            dwell=_DWELL, home_mode="major", exposition_labels=["I", "I"],
            tonic="I", seed=seed, salt=2,
        )
        again = draw_route(
            dwell=_DWELL, home_mode="major", exposition_labels=["I", "I"],
            tonic="I", seed=seed, salt=2,
        )
        assert first == again, (seed, first, again)
