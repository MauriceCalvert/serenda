"""The completion contract (planner_authority_specs.md S4.5, fixtures S14.1).

The second fixture is the one that makes "a chord statement, not a key statement"
falsifiable: a check that only read `local_key` would pass it wrongly.
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot
from common.testing.dto_builders import a_entry_spec, a_figuration_spec, a_plan
from planner.body_length import assert_body_lands_on_tonic
from planner.plan_invariants import assert_declared_total_matches_spans

_BAR: Fraction = Fraction(4, 4)


def _grid(*, function: str = "T", local_key: str = "C", root_pc: int = 0) -> HarmonicGrid:
    """Four bars whose LAST slot carries the given landing."""
    slots = [
        HarmonicSlot(start=Fraction(0), end=_BAR, local_key="C", function="T",
                     numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False),
        HarmonicSlot(start=_BAR, end=2 * _BAR, local_key="C", function="PD",
                     numeral="IV", root_pc=5, chord_pcs=frozenset({5, 9, 0}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False),
        HarmonicSlot(start=2 * _BAR, end=3 * _BAR, local_key="C", function="D",
                     numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=True),
        HarmonicSlot(start=3 * _BAR, end=4 * _BAR, local_key=local_key,
                     function=function, numeral="I", root_pc=root_pc,
                     chord_pcs=frozenset({root_pc, (root_pc + 4) % 12, (root_pc + 7) % 12}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False),
    ]
    return HarmonicGrid(slots=tuple(slots))


def check_body_lands_on_the_home_tonic() -> None:
    assert_body_lands_on_tonic(grid=_grid(), body_bars=4, bar_length=_BAR, home_key="C")


def check_body_ending_in_the_key_but_not_on_the_tonic_is_rejected() -> None:
    """THE fixture for "a chord statement, not a key statement"."""
    with pytest.raises(AssertionError, match="function"):
        assert_body_lands_on_tonic(grid=_grid(function="PD"), body_bars=4,
                                   bar_length=_BAR, home_key="C")


def check_body_ending_on_the_wrong_root_is_rejected() -> None:
    with pytest.raises(AssertionError, match="root pitch class"):
        assert_body_lands_on_tonic(grid=_grid(root_pc=7), body_bars=4, bar_length=_BAR,
                                   home_key="C")


def check_body_ending_in_the_wrong_key_is_rejected() -> None:
    with pytest.raises(AssertionError, match="home key"):
        assert_body_lands_on_tonic(grid=_grid(local_key="G", root_pc=7), body_bars=4,
                                   bar_length=_BAR, home_key="C")


def check_the_landing_is_read_at_the_body_end_not_the_grid_end() -> None:
    """A grid that runs past the body must be judged at the BODY's last bar: the close
    engine appends beyond it, and its slots are not the body's landing."""
    grid = _grid()
    past = HarmonicSlot(start=4 * _BAR, end=5 * _BAR, local_key="G", function="D",
                        numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
                        raised_natural_pcs=frozenset(), is_dominant_prep=False)
    extended = HarmonicGrid(slots=grid.slots + (past,))
    assert_body_lands_on_tonic(grid=extended, body_bars=4, bar_length=_BAR, home_key="C")


# ---- the two totals (S4.7) --------------------------------------------------
# The plan is BORN appended (close_append runs in the model's spine, unified_close.md Stage 3),
# so a cadenced plan already has total_bars != body_bars and the gate is meaningful. The only
# tautology is a Form with no cadence stamp (the canon: total == body, close_bars empty). These
# fixtures pin the appended state directly, so both assertions bite:
# would be tautologies.

def check_declared_total_matching_the_spans_passes() -> None:
    plan = a_plan(total_bars=14, body_bars=8, figurations=[a_figuration_spec(
        start_bar=1, bars=8)], cadences=[], episodes=[], entries=[])
    assert_declared_total_matches_spans(plan=plan, close_bars=range(9, 15))


def check_declared_total_short_of_the_spans_is_rejected() -> None:
    """The check that closes the `rest_fill` silence: a body one bar short of its spans."""
    plan = a_plan(total_bars=15, body_bars=9, figurations=[a_figuration_spec(
        start_bar=1, bars=8)], cadences=[], episodes=[], entries=[])
    with pytest.raises(ValueError, match="reach bar 8"):
        assert_declared_total_matches_spans(plan=plan, close_bars=range(10, 16))


def check_the_body_reach_counts_imitative_entries() -> None:
    """An imitative body whose LAST span is an ENTRY (the peroration abutting the close) reaches
    its declared end through that entry -- the reach the woven and block imitative plans need
    (unified_close.md Stage 3)."""
    plan = a_plan(total_bars=10, body_bars=8, entries=[a_entry_spec(bar=7, entry_bars=2)],
                  episodes=[], cadences=[], figurations=[])
    assert_declared_total_matches_spans(plan=plan, close_bars=range(9, 11))


def check_an_entry_running_past_the_declared_body_is_rejected() -> None:
    plan = a_plan(total_bars=10, body_bars=8, entries=[a_entry_spec(bar=8, entry_bars=2)],
                  episodes=[], cadences=[], figurations=[])
    with pytest.raises(ValueError, match="reach bar 9"):
        assert_declared_total_matches_spans(plan=plan, close_bars=range(9, 11))


def check_a_total_disagreeing_with_the_appended_close_is_rejected() -> None:
    """`len(close_bars)`, never the drawn ClosePlan: the check must agree with what the
    engine actually appended, not with a draw it did not honour."""
    plan = a_plan(total_bars=99, body_bars=8, figurations=[a_figuration_spec(
        start_bar=1, bars=8)], cadences=[], episodes=[], entries=[])
    with pytest.raises(ValueError, match="appended 6"):
        assert_declared_total_matches_spans(plan=plan, close_bars=range(9, 15))
