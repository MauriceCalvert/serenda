"""S9/S10's wiring gate: a `ModelPlan` built from the RULES obeys the laws the rules promote.

`cello_prelude_rules_layer.md` S6.2 called the engine swap "a new builder returning the same
aggregate" and S6.4 found that only three quarters possible -- the five surface tables still have no
piece-free source. `rules_plan` is that three quarters: the FORM is the drawn archetype's, the KEY
REGIONS are the promoted arc's, the DEVICES are the device grammar's, and the surface is still read
from a model file. This module holds it to the promoted bands.

THE TWO CHECKS THAT CARRY THE ARGUMENT. `check_the_home_share_stays_inside_the_promoted_band` is
there because the first working build did not: it read `away_length_fraction` (per region) and not
`home_share` (the whole), so a 46-bar piece put two two-bar regions away and came home for 0.90 of
its own bars against the family's 0.667-0.810. A per-part band does not bound a total.
`check_every_device_lies_inside_one_key_region` is S10's measurement -- 14 of 19 runs do, and 1 of
19 fills a phase -- asserted on real plans rather than on fixtures.

The model is drawn ONCE and reused across seeds: it supplies only the surface and the itinerary, and
what varies here is the form. A per-seed draw would make this module re-read the model directory
forty times to test nothing extra.
"""
from __future__ import annotations

import random

import pytest

from composition_model.solo_line_archetype import realise
from composition_model.solo_line_archetype_grammar import load_archetypes
from composition_model.solo_line_form_rules import load_form_rules
from composition_model.solo_line_plan import drawn_model, model_labels, model_metre
from composition_model.solo_line_rules_parts import regions
from composition_model.solo_line_rules_plan import rules_plan
from planner.key_journey_resolver import resolve_journey

_SLICE: str = "cello_prelude"
_HOME: str = "C"
_MODE: str = "major"
_SEEDS: range = range(24)
_ARCHETYPES: tuple[str, ...] = ("sequential", "spun")


@pytest.fixture(scope="module")
def world() -> dict:
    """The promoted rules, the archetypes and one drawn model -- read once for the whole module."""
    model = drawn_model(slice_name=_SLICE, seed=1, mode=_MODE)
    itinerary = tuple(model_labels(model=model))
    return {"rules": load_form_rules(slice_name=_SLICE),
            "shapes": {a.name: a for a in load_archetypes(slice_name=_SLICE)},
            "model": model, "itinerary": itinerary,
            "key_path": resolve_journey(_HOME, list(itinerary)),
            "metre": model_metre(model=model)}


def _plan(world: dict, archetype: str, seed: int):
    layout = realise(rng=random.Random(seed), archetype=world["shapes"][archetype])
    return rules_plan(slice_name=_SLICE, seed=seed, mode=_MODE, home_key=_HOME,
                      key_path=world["key_path"], metre=world["metre"],
                      itinerary=world["itinerary"], layout=layout, rules=world["rules"],
                      model=world["model"])


def _away(plan) -> list[int]:
    return [r.last_bar - r.first_bar + 1 for r in plan.regions[1:-1]]


# ---------------------------------------------------------------------------------- the tiling

@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_key_regions_tile_the_piece(world: dict, archetype: str) -> None:
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        assert plan.regions[0].first_bar == 1 and plan.regions[-1].last_bar == plan.bars
        for before, after in zip(plan.regions, plan.regions[1:]):
            assert before.last_bar + 1 == after.first_bar, f"{archetype} seed {seed}: a gap or overlap"
        assert len(plan.regions) == len(world["itinerary"])


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_phases_tile_the_piece_and_the_arch_coalesces(world: dict, archetype: str) -> None:
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        assert plan.phases[0].first_bar == 1 and plan.phases[-1].last_bar == plan.bars
        for before, after in zip(plan.arch, plan.arch[1:]):
            assert before.last_bar + 1 == after.first_bar
            assert before.name != after.name, f"{archetype} seed {seed}: two arch spans of one name"


# ---------------------------------------------------------------------------------- the promoted bands

@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_home_share_stays_inside_the_promoted_band(world: dict, archetype: str) -> None:
    """What is not away is home. The band bounds the WHOLE away stretch; the per-region band does not."""
    low, high = world["rules"].home_share
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        share = 1 - sum(_away(plan)) / plan.bars
        assert low <= share <= high, (
            f"{archetype} seed {seed}: home share {share:.3f} outside {world['rules'].home_share}")


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_every_away_region_stays_inside_the_promoted_length_band(world: dict, archetype: str) -> None:
    low, high = world["rules"].away_length
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        for length in _away(plan):
            assert length >= 1 and low * plan.bars <= length + 1 and length - 1 <= high * plan.bars, (
                f"{archetype} seed {seed}: an away region of {length} bars in {plan.bars} is outside "
                f"{world['rules'].away_length}")


# ---------------------------------------------------------------------------------- the devices

@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_every_device_lies_inside_one_key_region(world: dict, archetype: str) -> None:
    """S10's measurement, on real plans: a device is a HARMONIC object and does not cross a key."""
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        for device in plan.devices:
            holding = [r for r in plan.regions if r.first_bar <= device.first_bar <= r.last_bar]
            assert len(holding) == 1 and device.last_bar <= holding[0].last_bar, (
                f"{archetype} seed {seed}: device {device.first_bar}-{device.last_bar} leaves its key")


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_a_piece_carries_at_least_one_device(world: dict, archetype: str) -> None:
    """A form with nothing walking its harmony is the nine-pitch-class piece S10 exists to prevent."""
    for seed in _SEEDS:
        assert _plan(world, archetype, seed).devices, f"{archetype} seed {seed}: no device at all"


# ---------------------------------------------------------------------------------- refusals

def check_an_itinerary_that_never_leaves_home_is_refused(world: dict) -> None:
    with pytest.raises(AssertionError, match="at least three regions"):
        regions(rng=random.Random(1), rules=world["rules"], itinerary=("I", "I"),
                key_path=["C", "C"], bars=48)


def check_a_piece_too_short_for_its_away_regions_is_refused(world: dict) -> None:
    """Four bars cannot hold a departure, two away regions and a return, and it says which law stops it."""
    with pytest.raises(AssertionError):
        regions(rng=random.Random(1), rules=world["rules"], itinerary=world["itinerary"],
                key_path=world["key_path"], bars=4)
