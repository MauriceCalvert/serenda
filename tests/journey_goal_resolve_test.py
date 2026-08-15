"""Resolving a home-relative roman token to a HarmonicGoal (pure theory).

Falsifiable: a tonicising V of C is the G-major area; a tonicising iv of C is F minor; III
of A minor is the C-major relative; a non-tonicising token stays in the home key; a bad token
raises.
"""

import pytest

from planner.journey_goal_resolve import resolve_goal
from planner.journey_plan import HarmonicGoal


def check_tonicising_dominant_of_c_is_g_major() -> None:
    assert resolve_goal(home_key="C", token="V", tonicises=True) == HarmonicGoal(
        degree=5, key="G", tonicises=True
    )


def check_tonicising_subdominant_minor_of_c_is_f_minor() -> None:
    assert resolve_goal(home_key="C", token="iv", tonicises=True) == HarmonicGoal(
        degree=4, key="Fm", tonicises=True
    )


def check_mediant_of_a_minor_is_the_c_major_relative() -> None:
    assert resolve_goal(home_key="Am", token="III", tonicises=True) == HarmonicGoal(
        degree=3, key="C", tonicises=True
    )


def check_flat_seven_applies_the_accidental() -> None:
    # bVII of C major: degree-7 pc (B=11) lowered a semitone -> A# (sharp-default spelling).
    assert resolve_goal(home_key="C", token="bVII", tonicises=True) == HarmonicGoal(
        degree=7, key="A#", tonicises=True
    )


def check_functional_station_stays_in_home() -> None:
    # a dwelt-on dominant that does NOT become a key area: degree 5, key still home.
    assert resolve_goal(home_key="C", token="V", tonicises=False) == HarmonicGoal(
        degree=5, key="C", tonicises=False
    )


def check_opening_tonic_resolves_home() -> None:
    g = resolve_goal(home_key="Eb", token="I", tonicises=False)
    assert g == HarmonicGoal(degree=1, key="Eb", tonicises=False)


def check_unknown_numeral_is_rejected() -> None:
    with pytest.raises(AssertionError, match="unknown roman numeral"):
        resolve_goal(home_key="C", token="H", tonicises=True)


def check_empty_token_is_rejected() -> None:
    with pytest.raises(AssertionError, match="empty roman token"):
        resolve_goal(home_key="C", token="", tonicises=True)
