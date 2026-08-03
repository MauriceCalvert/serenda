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
# The `preludes` slice (125 movements), which the five prelude genres share since 2026-08-03;
# `fortspinnung.yaml` was one of the deleted classifier's five type files.
_GRAMMAR = load_schedule_grammar(_GDIR / "preludes.yaml")
_RECIPES = load_recipes(_GDIR / "base_recipes.yaml")


def _bars_of(device: str) -> int:
    """The slice's own MINED span where it has one, else the shared authored base recipe -- the
    same resolution `device_schedule_geometry.span_bars_of` performs for the composer."""
    return _GRAMMAR.bars_of(device, base=_RECIPES.span_bars(device))


# The largest span any one device can add. It is what bounds the length-targeted walk's overshoot
# (the walk stops the first time the accumulated span plus the cadence reaches the target, so the
# last device drawn can carry the plan a full span past it). DERIVED, never a literal: on this
# slice the ground device D.trade is 33 bars against the old authored 6, and a hardcoded margin
# would silently become a different claim the moment a slice is re-mined.
_MAX_SPAN: int = max(_bars_of(d) for d in _GRAMMAR.transitions)


def _span(plan: list[str]) -> int:
    return sum(_bars_of(d) for d in plan)


def check_length_targeted_walk_reaches_the_target_for_any_seed():
    """A target of N span-bars yields a plan that REACHES N for every seed and overshoots by at
    most one device span -- the walk stops the first time the accumulated span plus the cadence
    reaches N, so the last device drawn can carry it that far past. Every device in this grammar
    has a non-terminal successor, so the walk never runs out before reaching the target.

    Falsifiable: the emergent R-walk on the same grammar gives 12 to 120 bars across these seeds,
    an order of magnitude of spread, and the checks below fail on any of it."""
    target = 29
    spans = []
    for seed in (1000, 1005, 1007, 1010, 1028, 1041):
        plan = walk_schedule(_GRAMMAR, rng=random.Random(seed),
                             target_bars=target, bars_of=_bars_of)
        assert plan[-1] == "D.close", "the plan must terminate on the cadence"
        s = _span(plan)
        spans.append(s)
        assert target <= s <= target + _MAX_SPAN + _bars_of("D.close"), (
            f"seed {seed}: span {s} is not within one device span of target {target}")
    assert max(spans) - min(spans) <= _MAX_SPAN, (
        f"the spread across seeds cannot exceed one device span, got {spans}")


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
    """With no --bars the length stays EMERGENT: it is the seed's own tour, so two seeds give two
    different lengths and neither is the number a request would have fixed. Falsifiable: if the
    target leaked into the default path both would be 30, and equal.

    Asserted as a DIFFERENCE rather than "seed 1007 self-sizes under 30", which is what stood here
    while the authored spans made every device 2-6 bars. On the mined `preludes` slice the ground
    device alone is 33, so a short emergent walk is no longer the small number it was -- the
    property is that length varies with the seed, not that it is small."""
    lengths = {
        seed: compose(brief_dict={"genre": "prelude_fortspinnung", "seed": seed, "home_key": "C"},
                      output_dir=None, total_bars=None, trace=False, humanise_profile=None
                      ).plan.total_bars
        for seed in (1007, 1041)}
    assert len(set(lengths.values())) == 2, (
        f"emergent length must vary with the seed, got {lengths}")
    assert 30 not in lengths.values(), (
        f"an emergent length landing on the request's 30 would not falsify a leak, got {lengths}")
