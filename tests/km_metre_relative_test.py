"""Metre-relative kopfmotiv head rhythms (gigue_0136_closure.md Change 1).

The starvation-gated selector must (a) leave every currently-generating cell
byte-identical, (b) serve running heads in 6/8 where the absolute catalogue starves,
(c) never emit an off-grid duration, and (d) throw where no ratio fits (no fallback).
Each check ships the fixture it rejects.
"""

from fractions import Fraction

import pytest

from theory.rhythm_km_templates import (
    _instantiate_on_grid,
    _ratio_of,
    enumerate_km_rhythm_patterns,
)
from theory.sg_constants import VALID_DURATIONS

F = Fraction

# Zone geometry per metre/length (bl = num/den whole-notes; total = bl * L).
_M_4_4 = F(1)
_M_6_8 = F(3, 4)
_M_12_8 = F(12, 8)


def _enum(bl: Fraction, length: int, archetype: str) -> list[list[Fraction]]:
    return enumerate_km_rhythm_patterns(
        total_dur=bl * length, length_bars=length, bl=bl,
        rhythmic_archetype=archetype,
    )


# --- (a) superset invariance: nothing that generates today moves --------------

def check_running_4_4_L2_reproduces_authored() -> None:
    """4/4 running keeps all six authored templates in YAML order (unchanged)."""
    got = _enum(_M_4_4, 2, "running")
    assert got == [
        [F(1, 2), F(1, 8), F(1, 8)],
        [F(1, 8), F(1, 8), F(1, 2)],
        [F(3, 8), F(1, 4), F(1, 8)],
        [F(3, 8), F(1, 8), F(1, 8), F(1, 8)],
        [F(1, 8), F(1, 8), F(1, 4), F(1, 4)],
        [F(1, 4), F(1, 4), F(1, 8), F(1, 8)],
    ]


def check_suspensive_4_4_L2_still_drops_the_long_template() -> None:
    """The 1.0-sum suspensive template stays dropped at 4/4 L2 (cap 5/6): 5 heads,
    not the rescued 6 the maximal policy would give -- the starvation-gate must NOT
    down-scale when the authored set is non-empty."""
    got = _enum(_M_4_4, 2, "suspensive")
    assert len(got) == 5
    assert [F(3, 8), F(1, 8), F(1, 4), F(1, 4)] not in got  # sum 1.0, > 5/6


def check_siciliano_dotted_6_8_L2_unchanged() -> None:
    """The ear-approved siciliano (6/8, dotted, L2) keeps its single authored template
    -- its authored set is non-empty (the 1/2-sum template fits cap 5/8), so the
    starvation-gate returns it alone and does not down-scale the 3/4-sum templates."""
    got = _enum(_M_6_8, 2, "dotted")
    assert got == [[F(3, 16), F(1, 16), F(3, 16), F(1, 16)]]


# --- (b) 6/8 running is served (the gigue) ------------------------------------

def check_running_6_8_L2_serves_six_metre_native_heads() -> None:
    """The gigue's starved cell fills: six distinct running heads, each one
    dotted-quarter compound beat (3/8), all on the grid, none over the 5/8 cap."""
    got = _enum(_M_6_8, 2, "running")
    assert len(got) == 6
    assert len({tuple(p) for p in got}) == 6  # distinct
    for pat in got:
        assert sum(pat, F(0)) == F(3, 8)
        assert all(d in VALID_DURATIONS for d in pat)


def check_running_6_8_L2_reject_fixture_is_todays_absolute() -> None:
    """The absolute catalogue (all running templates sum 3/4) yields ZERO under the
    zone band [1/4, 5/8] -- the fixture this fix rejects."""
    cap = (_M_6_8 * 2 - _M_6_8 / 3) / 2
    for pat in [[F(1, 2), F(1, 8), F(1, 8)], [F(3, 8), F(1, 8), F(1, 8), F(1, 8)]]:
        assert sum(pat, F(0)) > cap  # every authored running head overflows 5/8


# --- (c) grid soundness -------------------------------------------------------

def check_off_grid_ratio_yields_none() -> None:
    """A ratio that lands on 5 or 7 slots at every t is dropped, never rounded."""
    assert _instantiate_on_grid(
        (5, 1), min_zone=F(1, 4), km_dur_cap=F(5, 8),
        km_min=2, km_max=6, min_duration=F(1, 16),
    ) is None


def check_ratio_derivation() -> None:
    assert _ratio_of([F(1, 2), F(1, 8), F(1, 8)]) == (4, 1, 1)
    assert _ratio_of([F(3, 8), F(1, 4), F(1, 8)]) == (3, 2, 1)


def check_every_emitted_duration_is_valid() -> None:
    for archetype in ("running", "dotted", "suspensive", "mixed"):
        for pat in _enum(_M_6_8, 2, archetype):
            assert all(d in VALID_DURATIONS for d in pat)


# --- (d) no fallback: an unrepresentable cell throws --------------------------

def check_unrepresentable_cell_throws() -> None:
    """12/8 L1 running: the zone is exactly 1/2 and no integer scale of a 6-unit
    running ratio lands there on the grid -> loud assert, never a wrong-length head."""
    with pytest.raises(AssertionError):
        _enum(_M_12_8, 1, "running")


# --- determinism --------------------------------------------------------------

def check_deterministic() -> None:
    assert _enum(_M_6_8, 2, "running") == _enum(_M_6_8, 2, "running")
    assert _enum(_M_4_4, 2, "suspensive") == _enum(_M_4_4, 2, "suspensive")
