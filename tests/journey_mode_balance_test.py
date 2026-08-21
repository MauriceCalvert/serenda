"""Tests for the mode-balance guard (operator ruling 2026-08-21).

The home mode must dominate; opposite-mode excursions are a strict minority
capped at Bach's measured ceiling (canonical.db, 15 inventions: MAX 0.44).
Every checker that asserts admissibility is paired with a fixture it MUST
reject, so the guard is falsifiable.
"""
import pytest

from planner.journey_mode_balance import (
    MODE_EXCURSION_BAR_FRACTION_MAX,
    draw_mode_balanced_route,
    keeps_home_mode_dominant,
    non_home_mode_bar_fraction,
)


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
# draw_mode_balanced_route -- the seed draw never strands the home mode
# ---------------------------------------------------------------------------

def check_draw_never_strands_home_mode_over_all_seeds() -> None:
    # The C-major invention route [V, vi, ii]: every seed must keep C major
    # dominant, and none may draw the [vi, ii] (C-Am-Dm-C) minority route.
    forbidden = ["I", "I", "vi", "ii", "I"]
    for seed in range(200):
        route = draw_mode_balanced_route(
            exposition_labels=["I", "I"], dev_journey=["V", "vi", "ii"],
            tonic="I", home_mode="major", seed=seed, salt=0,
        )
        assert keeps_home_mode_dominant(journey_labels=route, home_mode="major"), route
        assert route != forbidden, f"seed {seed} drew the mode-minority route"


def check_draw_throws_when_no_route_keeps_home_dominant() -> None:
    # A pathological pool whose every option is opposite-mode: no admissible
    # route exists -> throw, never fall back.
    with pytest.raises(AssertionError):
        draw_mode_balanced_route(
            exposition_labels=["I"], dev_journey=["vi", "ii", "iii"],
            tonic="I", home_mode="major", seed=1, salt=0,
        )
