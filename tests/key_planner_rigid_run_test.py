"""The rigid-run condition on the arrival draw: adjacent key areas of exactly one or two minimum
blocks fix equal entry gaps, a run the W1 ruler refuses at every draw, so the draw avoids it.

Bars are counted by hand (E008): a 4-bar block, opening area at bar 3.
"""
from __future__ import annotations

import random

import pytest

from planner.key_planner import allocate_key_bars
from planner.key_planner_arrival_jitter import minimum_total_bars, rigid_run

_BLOCK: int = 4
_RUN: int = 3


def _journey(*bars: int) -> list[tuple[int, str]]:
    return [(1, "C"), *((b, "G") for b in bars)]


def check_a_one_block_area_then_a_two_block_area_is_a_rigid_run() -> None:
    # areas 3..7 (4), 7..15 (8): gaps 4 | 4, 4 -> three equal fixed gaps
    assert rigid_run(journey=_journey(7, 15, 23), opening=3, gap_bars=_BLOCK, run_gaps=_RUN)


def check_a_free_area_breaks_the_run() -> None:
    # 7..16 is nine bars: its blocks may differ, so only two gaps are fixed before it
    assert not rigid_run(journey=_journey(7, 16, 24), opening=3, gap_bars=_BLOCK, run_gaps=_RUN)


def check_a_lone_rigid_area_is_not_a_run() -> None:
    assert not rigid_run(journey=_journey(9, 17, 26), opening=3, gap_bars=_BLOCK, run_gaps=_RUN)


def check_off_when_no_gap_is_named() -> None:
    assert not rigid_run(journey=_journey(7, 15, 23), opening=3, gap_bars=0, run_gaps=_RUN)


def check_the_floor_gains_one_bar_of_slack() -> None:
    kw: dict = dict(arrivals=3, min_area_bars=4, last_area_min_bars=6, first_arrival_min_bar=7)
    assert minimum_total_bars(rigid_gap_bars=_BLOCK, rigid_run_gaps=_RUN, **kw) == (
        minimum_total_bars(**kw) + 1)


@pytest.mark.parametrize("seed", range(24))
def check_the_conditioned_draw_never_returns_a_rigid_run(seed: int) -> None:
    keys: list[str] = ["C", "G", "Am", "Em", "C"]
    journey = allocate_key_bars(
        keys=keys, total_bars=minimum_total_bars(
            arrivals=4, min_area_bars=4, last_area_min_bars=6, first_arrival_min_bar=7,
            rigid_gap_bars=_BLOCK, rigid_run_gaps=_RUN) + 3,
        jitter_rng=random.Random(seed), min_area_bars=4, last_area_min_bars=6,
        first_arrival_min_bar=7, rigid_gap_bars=_BLOCK, rigid_run_gaps=_RUN)
    assert not rigid_run(journey=journey, opening=3, gap_bars=_BLOCK, run_gaps=_RUN)
