"""Falsifiable tests: --bars fixes a device_schedule genre's length for ANY seed.

The device walk is LENGTH-TARGETED when a bar count is requested (brief.schedule_bars, from --bars):
it draws mined devices until their spans fill the target, so the SEED varies the content (which
devices/cells) and the REQUEST fixes the length. Without a request, length stays EMERGENT from R
(the per-seed spun-tour length) -- backward compatible.
"""
import random
from pathlib import Path

import pytest

from common.constants import _ROOT
from device_schedule.grammar_load import load_schedule_grammar
from device_schedule.grammar_recipes import load_recipes
from device_schedule.walk import walk_schedule
from driver import compose

_GDIR: Path = _ROOT / "data" / "grammars" / "device_schedule"
_GRAMMAR = load_schedule_grammar(_GDIR / "fortspinnung.yaml")
_RECIPES = load_recipes(_GDIR / "base_recipes.yaml")


def _span(plan: list[str]) -> int:
    return sum(_RECIPES.span_bars(d) for d in plan)


def check_length_targeted_walk_fills_the_target_for_any_seed():
    """A target of N span-bars yields a plan whose span-sum is ~N for EVERY seed (bounded above by
    one device span, since the walk stops once the accumulated span plus the cadence reaches N).
    Falsifiable: the emergent R-walk gives wildly different lengths across seeds (9..36)."""
    target = 29
    spans = []
    for seed in (1000, 1005, 1007, 1010, 1028, 1041):
        plan = walk_schedule(_GRAMMAR, rng=random.Random(seed),
                             target_bars=target, bars_of=_RECIPES.span_bars)
        assert plan[-1] == "D.close", "the plan must terminate on the cadence"
        s = _span(plan)
        spans.append(s)
        assert target - 2 <= s <= target + 6, f"seed {seed}: span {s} not near target {target}"
    assert max(spans) - min(spans) <= 6, f"lengths must cluster near the target, got {spans}"


def check_length_target_needs_a_span_cost():
    """Requesting a length target without a bars_of span-cost asserts (the walk cannot know when the
    drawn devices have filled the target). Falsifiable: a walk that silently used R would not raise."""
    with pytest.raises(AssertionError, match="bars_of"):
        walk_schedule(_GRAMMAR, rng=random.Random(1), target_bars=29, bars_of=None)


def check_bars_request_fixes_length_for_any_seed():
    """--bars N (brief.schedule_bars) makes any seed compose EXACTLY N bars -- the request fixes the
    length, the seed varies the content. Falsifiable: without the target, seed 1007 self-sizes to 9
    bars while others run to 30+ (the lottery this replaces)."""
    for seed in (1005, 1007, 1011):
        r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": seed, "home_key": "C"},
                    output_dir=None, total_bars=30, trace=False, humanise_profile=None)
        assert r.plan.total_bars == 30, f"seed {seed}: {r.plan.total_bars} bars, expected 30"


def check_no_bars_request_keeps_emergent_length():
    """With no --bars the length stays EMERGENT (backward compatible): the short-walk seed 1007
    self-sizes small, NOT 30. Falsifiable: if the target leaked into the default path this would
    also be 30."""
    r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": 1007, "home_key": "C"},
                output_dir=None, total_bars=None, trace=False, humanise_profile=None)
    assert r.plan.total_bars < 30, \
        f"emergent length should be small for the short-walk seed 1007, got {r.plan.total_bars}"
