"""common.domain_break_plan: the swell's outcome (stage A3b, design S2.1).

MUST REJECT: a why outside the set; realised under any why but `realised` (and unrealised under it); a realised swell
with no panel; a panel that is no (1-based bar, bars); a short or breathing panel with no panel.
"""
import pytest

from common.domain_break_plan import (SWELL_WHY_BREATH, SWELL_WHY_MEMBER, SWELL_WHY_REALISED, SWELL_WHY_SHORT,
                                      SwellOutcome)


def check_a_realised_and_an_unrealised_outcome() -> None:
    assert SwellOutcome(realised=True, panel=(20, 3), member="BWV 821", why=SWELL_WHY_REALISED).realised
    assert not SwellOutcome(realised=False, panel=None, member="BWV 899", why=SWELL_WHY_MEMBER).realised


def check_a_why_outside_the_set_is_refused() -> None:
    with pytest.raises(AssertionError, match="why is not one of"):
        SwellOutcome(realised=False, panel=None, member="BWV 899", why="trills")


def check_realised_follows_the_why() -> None:
    with pytest.raises(AssertionError, match="realised exactly when"):
        SwellOutcome(realised=True, panel=(14, 2), member="BWV 860", why=SWELL_WHY_BREATH)
    with pytest.raises(AssertionError, match="realised exactly when"):
        SwellOutcome(realised=False, panel=(14, 2), member="BWV 860", why=SWELL_WHY_REALISED)


def check_a_realised_swell_without_a_panel_is_refused() -> None:
    with pytest.raises(AssertionError, match="runs over a placed panel"):
        SwellOutcome(realised=True, panel=None, member="BWV 860", why=SWELL_WHY_REALISED)


def check_a_bad_panel_is_refused() -> None:
    with pytest.raises(AssertionError, match="is no \\(1-based first bar, bars\\)"):
        SwellOutcome(realised=True, panel=(0, 2), member="BWV 860", why=SWELL_WHY_REALISED)
    with pytest.raises(AssertionError, match="a placed panel, kept inert"):
        SwellOutcome(realised=False, panel=None, member="BWV 860", why=SWELL_WHY_SHORT)
