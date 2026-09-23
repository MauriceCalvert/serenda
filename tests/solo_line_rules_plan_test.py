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

THE THREE THAT WIRING ADDED, each a fault that only putting this plan on the compose path could
find. `check_no_pedal_block_covers_the_final_bar`: `solo_line_bass` refuses a plan whose pedal
reaches the piece's own stated final sonority, and the first build's closing block could.
`check_the_close_does_not_open_on_the_dominant_block`: the arch's `close` is where the final cadence
ARRIVES, so a bar that is both the close's first and the dominant block's first is narrowed to the
tonic and to the dominant at once and the walk refuses -- which every seed of a tonic-closing form
did. `check_every_pedal_stands_on_a_degree_of_the_key_it_opens_in`: every block stood on pitch class
0 until this was wired, and a C pedal under every prelude in every key is invisible in a C-major
test, so this one is asserted in a key that is not C.

The model is drawn ONCE and reused across seeds: it supplies only the surface, and what varies here
is the form. A per-seed draw would make this module re-read the model directory forty times to test
nothing extra. The ITINERARY is the synthesis's, as it is on the compose path.
"""
from __future__ import annotations

import random

import pytest

from composition_model.solo_line_archetype import realise
from composition_model.solo_line_bass import bar_chord
from composition_model.solo_line_archetype_grammar import load_archetypes
from composition_model.solo_line_form_rules import load_form_rules
from composition_model.solo_line_plan import drawn_model, model_metre
from composition_model.solo_line_rules_parts import regions
from composition_model.solo_line_rules_draw import composed_plan
from composition_model.solo_line_rules_plan import rules_plan
from composition_model.solo_line_synth import synthesized_plan
from composition_model.solo_line_top_grammar import load_top_grammar
from composition_model.solo_line_walk_anchors import NUMERALS, natural_scale, pinned_bars
from composition_model.solo_line_windows import apex_seat
from planner.key_journey_resolver import resolve_journey
from tests.solo_line_fixtures import COMPASS, drawn_grid
from theory.harmony_scale import parse_key
from theory.metre import bar_length

_SLICE: str = "cello_prelude"
_HOME: str = "C"
# A key whose tonic is NOT pitch class 0, so a pedal left on the old hardcoded 0 cannot pass.
_AWAY_HOME: str = "A"
_MODE: str = "major"
_SEEDS: range = range(24)
_ARCHETYPES: tuple[str, ...] = ("sequential", "spun")
_CLOSE: str = "close"
_PEDAL_BLOCK: str = "pedal_block"
# Two keys whose dominant triad holds no G. The retired `apex_ceiling` law put G4 on every apex, so
# every rules-built plan in either key refused at its apex bar -- and C, where V holds G, hid it.
_KEYS_WITHOUT_G_IN_V: tuple[str, ...] = ("G", "D")
_APEX_SEEDS: range = range(8)
_PITCH_CLASSES: int = 12


@pytest.fixture(scope="module")
def world() -> dict:
    """The promoted rules, the archetypes and one drawn model -- read once for the whole module."""
    itinerary = synthesized_plan(slice_name=_SLICE, seed=1, mode=_MODE).itinerary
    return {"rules": load_form_rules(slice_name=_SLICE),
            "shapes": {a.name: a for a in load_archetypes(slice_name=_SLICE)},
            "model": drawn_model(slice_name=_SLICE, seed=1, mode=_MODE), "itinerary": itinerary,
            "key_path": resolve_journey(_HOME, list(itinerary)),
            "metre": model_metre(model=drawn_model(slice_name=_SLICE, seed=1, mode=_MODE))}


def _plan(world: dict, archetype: str, seed: int, home: str = _HOME):
    layout = realise(rng=random.Random(seed), archetype=world["shapes"][archetype])
    return rules_plan(slice_name=_SLICE, seed=seed, mode=_MODE, home_key=home,
                      key_path=resolve_journey(home, list(world["itinerary"])),
                      metre=world["metre"], itinerary=world["itinerary"], layout=layout,
                      archetype=world["shapes"][archetype], rules=world["rules"],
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


# ---------------------------------------------------------------------------------- the pedal blocks

@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_no_pedal_block_covers_the_final_bar(world: dict, archetype: str) -> None:
    """The final bar is the piece's own stated sonority, and `solo_line_bass.segments` refuses a
    plan whose pedal reaches it -- which of them holds that bar's bass would be undecided."""
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        for pedal in plan.pedals:
            assert pedal.last_bar < plan.bars, (
                f"{archetype} seed {seed}: pedal {pedal.degree} {pedal.first_bar}-{pedal.last_bar} "
                f"covers the final bar {plan.bars}")


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_close_does_not_open_on_the_dominant_block(world: dict, archetype: str) -> None:
    """`solo_line_walk_anchors` narrows the arch close's first bar to the TONIC and the dominant
    block's first bar to the DOMINANT. One bar cannot be both, so a form that closes over the
    dominant has its closing phase cut and the arch's close is the tail after the pedal."""
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        close = next(span for span in plan.arch if span.name == _CLOSE)
        assert close.first_bar != plan.pedals[plan.block].first_bar, (
            f"{archetype} seed {seed}: bar {close.first_bar} opens the close AND the dominant block")
        assert close.last_bar == plan.bars and close.first_bar > 1, (
            f"{archetype} seed {seed}: the arch close {close} does not end the piece")


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_arch_splits_a_closing_phase_that_is_a_pedal_block(world: dict, archetype: str) -> None:
    """S9.4 rule 4, seen in the arch: `spun` closes over the dominant, so its closing phase is a
    pedal block with a close on the end; `sequential` closes over the tonic and its closing phase
    is the close entire, with the block the apex sings over inside the piece."""
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        opens_close = plan.phases[-1].first_bar
        closing_block = plan.pedals[plan.block].first_bar == opens_close
        assert closing_block == (world["shapes"][archetype].closes_over == "V"), (
            f"{archetype} seed {seed}: it closes over {world['shapes'][archetype].closes_over} and "
            f"its dominant block {'does' if closing_block else 'does not'} open the close")
        # The span HOLDING the closing phase's first bar, not the spans starting at it: an arch
        # span coalesces backwards, so a closing pedal after an interior one is one `pedal_block`.
        holding = next(s for s in plan.arch if s.first_bar <= opens_close <= s.last_bar)
        close = next(s for s in plan.arch if s.name == _CLOSE)
        assert holding.name == (_PEDAL_BLOCK if closing_block else _CLOSE), (
            f"{archetype} seed {seed}: bar {opens_close} opens the closing phase and its arch span "
            f"is {holding.name}")
        assert close.first_bar == (plan.pedals[plan.block].last_bar + 1 if closing_block
                                   else opens_close), (
            f"{archetype} seed {seed}: the close opens at {close.first_bar}, not where its pedal "
            f"leaves off")


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_every_pedal_stands_on_a_degree_of_the_key_it_opens_in(world: dict,
                                                                archetype: str) -> None:
    """Asserted in A major, whose tonic is not pitch class 0: every block stood on 0 until the
    plan was wired, and in C major a hardcoded 0 reads as a perfectly good tonic pedal."""
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed, home=_AWAY_HOME)
        for pedal in plan.pedals:
            key = _AWAY_HOME if pedal.block else next(
                r.key for r in plan.regions if r.first_bar <= pedal.first_bar <= r.last_bar)
            assert pedal.pitch_class == natural_scale(parse_key(key))[NUMERALS.index(pedal.degree)], (
                f"{archetype} seed {seed}: the {pedal.degree} pedal at bar {pedal.first_bar} stands "
                f"on pitch class {pedal.pitch_class}, which is not that degree of {key}")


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
def check_no_device_covers_a_bar_the_architecture_has_pinned(world: dict, archetype: str) -> None:
    """A run forces a link out of every bar it covers, and the cadence, the bar before it, the
    dominant block's first bar and the piece's own first and last bars are already narrowed to ONE
    root. Five of the first thirteen seeds the wired plan composed refused for exactly this, each
    reported by `solo_line_walk` as an architecture that cannot be realised from bar 1."""
    for seed in _SEEDS:
        plan = _plan(world, archetype, seed)
        fixed = pinned_bars(arch=plan.arch, pedals=plan.pedals, block=plan.block, bars=plan.bars)
        assert fixed, f"{archetype} seed {seed}: no bar at all is pinned, so this proves nothing"
        for device in plan.devices:
            covered = fixed.intersection(range(device.first_bar, device.last_bar + 1))
            assert not covered, (
                f"{archetype} seed {seed}: the device at {device.first_bar}-{device.last_bar} "
                f"covers pinned bar(s) {sorted(covered)}")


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


# ---------------------------------------------------------------------------------- the apex

def _apex_chord(plan, grid) -> frozenset[int]:
    return bar_chord(grid=grid, onset=(plan.apex.bars[0] - 1) * bar_length(plan.metre))[1]


@pytest.mark.parametrize("home", _KEYS_WITHOUT_G_IN_V)
def check_the_apex_is_its_chords_highest_member_inside_the_top_band(home: str) -> None:
    """The apex follows the key: the walk admits a root at the apex bar in G and in D (it refused
    every seed there while the apex was a fixed G4), and the pitch is the highest member of that
    bar's own chord inside the slice's mined top band -- the band, not a number, is the ceiling.

    Read on the plan a COMPOSE builds (`composed_plan`), not on this module's fixture: the fixture
    holds one itinerary across every seed, which pairs forms and key paths the compose path never
    draws together, and a refusal there says nothing about a piece anyone composes."""
    band = load_top_grammar(slice_name=_SLICE).band
    for seed in _APEX_SEEDS:
        plan = composed_plan(slice_name=_SLICE, seed=seed, mode=_MODE, home_key=home)
        grid, _rng = drawn_grid(plan, seed)
        where = plan.model
        pcs = _apex_chord(plan, grid)
        apex = apex_seat(apex=plan.apex, grid=grid, bar_length=bar_length(plan.metre), band=band,
                         compass=COMPASS)
        assert apex % _PITCH_CLASSES in pcs and band[0] <= apex <= band[1], (
            f"{where} in {home}: apex {apex} is not a member of {sorted(pcs)} in {band}")
        assert not any(m % _PITCH_CLASSES in pcs for m in range(apex + 1, band[1] + 1)), (
            f"{where} in {home}: a higher member of {sorted(pcs)} fits under {band[1]}")


def check_an_apex_band_outside_the_instrument_refuses() -> None:
    """MUST REJECT: a slice whose top band leaves the instrument belongs to another instrument."""
    plan = composed_plan(slice_name=_SLICE, seed=0, mode=_MODE, home_key=_KEYS_WITHOUT_G_IN_V[0])
    grid, _rng = drawn_grid(plan, 0)
    band = load_top_grammar(slice_name=_SLICE).band
    with pytest.raises(AssertionError, match="leaves the instrument's compass"):
        apex_seat(apex=plan.apex, grid=grid, bar_length=bar_length(plan.metre), band=band,
                  compass=(band[0], band[1] - 1))


def check_an_apex_chord_with_no_member_in_the_band_refuses() -> None:
    """MUST REJECT: a band holding no member of the apex bar's chord has no apex to offer."""
    plan = composed_plan(slice_name=_SLICE, seed=0, mode=_MODE, home_key=_KEYS_WITHOUT_G_IN_V[0])
    grid, _rng = drawn_grid(plan, 0)
    pcs = _apex_chord(plan, grid)
    outside = next(m for m in range(COMPASS[0], COMPASS[1] + 1) if m % _PITCH_CLASSES not in pcs)
    with pytest.raises(AssertionError, match="has no member inside the top band"):
        apex_seat(apex=plan.apex, grid=grid, bar_length=bar_length(plan.metre), band=(outside, outside),
                  compass=COMPASS)
