"""S10's gate: a harmonic device is drawn WHOLE and seated in a KEY REGION, never on a phrase.

`cello_prelude_rules_layer.md` S10.4 had flagged the placement as the one thing the device reduction
did not measure, and named the honest first guess: any interior phase may carry one. The measurement
refutes that guess -- 1 of 19 runs fills a phase, 7 of 19 stay inside one, 4 of 19 begin where a
phase begins -- and answers instead that a device is a HARMONIC object: 14 of 19 lie inside ONE key
region. `check_every_drawn_device_lies_inside_one_key_region` is that finding turned into a gate.

The second argument the suite has to carry is that a shape is drawn WHOLE. A device's classes, its
length and its chord offsets were one decision; drawing a length from [5, 10] and a pair from a
histogram would compose a device nobody wrote, which is precisely the `bars_per_phase` fault S9 was
given to fix. `check_every_drawn_shape_is_one_the_family_wrote` asserts the output stays inside the
promoted pool.

REFUSALS. Six malformed shapes, three malformed pools, and a piece whose every region is shorter
than every shape -- that last one must come back with no device rather than throw or loop.
"""
from __future__ import annotations

import random

import pytest

from common.domain_devices import ArchetypeDevices, DeviceShape
from common.domain_model_parts import PlanRegion
from composition_model.solo_line_devices import draw_devices, load_devices

_SLICE: str = "cello_prelude"
_ARCHETYPES: tuple[str, ...] = ("sequential", "spun")
# The promoted pool sizes: every `sequential` run is layable, six of `spun`'s ten are not.
_LAYABLE: dict[str, int] = {"sequential": 9, "spun": 4}
_SEEDS: range = range(40)


def _shape(**over) -> dict:
    return {"classes": ("falling_fifth", "rising_step"), "bars": 5,
            "offsets": (0, 1, 2, 3, 4)} | over


def _regions(*spans: tuple[int, int]) -> tuple[PlanRegion, ...]:
    """Key regions with the fields a device never reads, so a fixture states only its bars."""
    return tuple(PlanRegion(degree="I", key="C", first_bar=lo, last_bar=hi, entry=())
                 for lo, hi in spans)


# ---------------------------------------------------------------------------------- the shape record

def check_a_well_formed_shape_is_accepted() -> None:
    shape = DeviceShape(**_shape())
    assert shape.chords == 5 and shape.bars == 5


def check_a_shape_with_a_gap_in_its_chords_is_accepted() -> None:
    """BWV 1009's 65-70 run walks four chords over six bars; a bar with no chord holds the one before."""
    assert DeviceShape(**_shape(bars=6, offsets=(0, 2, 3, 5))).chords == 4


@pytest.mark.parametrize("over, why", [
    ({"classes": ("falling_fifth",)}, "one class is not a period-2 run"),
    ({"classes": ("falling_fifth", "rising_step", "rising_fifth")}, "three classes is not period 2"),
    ({"classes": ("falling_fifth", "falling_fifth")}, "a run alternates two DIFFERENT classes"),
    ({"classes": ("falling_sixth", "rising_step")}, "not a root-motion class"),
    ({"offsets": (1, 2, 3, 4)}, "a device starts at its own first bar"),
    ({"offsets": (0, 1, 2, 3)}, "the last chord must reach the last bar"),
    ({"offsets": (0, 2, 2, 3, 4)}, "one chord per bar, rising"),
])
def check_a_malformed_shape_is_refused(over: dict, why: str) -> None:
    with pytest.raises(AssertionError):
        DeviceShape(**_shape(**over))
    assert why


@pytest.mark.parametrize("over", [
    {"shapes": ()},
    {"bars_per_run": 0.0},
    {"runs": 0},
])
def check_a_malformed_pool_is_refused(over: dict) -> None:
    fields = {"archetype": "spun", "bars_per_run": 20.0, "runs": 3,
              "shapes": (DeviceShape(**_shape()),)} | over
    with pytest.raises(AssertionError):
        ArchetypeDevices(**fields)


# ---------------------------------------------------------------------------------- the promoted pool

@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_promoted_pool_loads_with_the_layable_count_it_publishes(archetype: str) -> None:
    pool = load_devices(slice_name=_SLICE, archetype=archetype)
    assert len(pool.shapes) == _LAYABLE[archetype]
    assert len(pool.shapes) <= pool.runs and pool.bars_per_run > 0


def check_an_unknown_archetype_names_the_file_and_refuses() -> None:
    with pytest.raises(AssertionError, match="devices.yaml"):
        load_devices(slice_name=_SLICE, archetype="through_composed")


# ---------------------------------------------------------------------------------- the draw

def _drawn(archetype: str, seed: int, spans: tuple[tuple[int, int], ...]):
    regions = _regions(*spans)
    return regions, draw_devices(rng=random.Random(seed), slice_name=_SLICE,
                                 archetype=archetype, regions=regions)


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_every_drawn_device_lies_inside_one_key_region(archetype: str) -> None:
    """The measured rule, and the one this module exists for: 14 of 19 runs do, and a drawn one always
    does. A device that straddled a key boundary would be walking a modulation nothing planned."""
    for seed in _SEEDS:
        regions, devices = _drawn(archetype, seed, ((1, 20), (21, 44), (45, 80)))
        for device in devices:
            holding = [r for r in regions if r.first_bar <= device.first_bar <= r.last_bar]
            assert len(holding) == 1, f"seed {seed}: {device} starts in {len(holding)} regions"
            assert device.last_bar <= holding[0].last_bar, (
                f"seed {seed}: {device.first_bar}-{device.last_bar} leaves its region "
                f"{holding[0].first_bar}-{holding[0].last_bar}")


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_every_drawn_shape_is_one_the_family_wrote(archetype: str) -> None:
    """Drawn WHOLE: the classes, the length and the offsets arrive together or not at all."""
    written = {(s.classes, s.bars, s.offsets)
               for s in load_devices(slice_name=_SLICE, archetype=archetype).shapes}
    for seed in _SEEDS:
        _regs, devices = _drawn(archetype, seed, ((1, 30), (31, 70)))
        for device in devices:
            offsets = tuple(bar - device.first_bar for bar in device.positions)
            assert (device.classes, device.last_bar - device.first_bar + 1, offsets) in written


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_devices_never_overlap(archetype: str) -> None:
    for seed in _SEEDS:
        _regs, devices = _drawn(archetype, seed, ((1, 25), (26, 50), (51, 90)))
        for before, after in zip(devices, devices[1:]):
            assert before.last_bar < after.first_bar, f"seed {seed}: {before} runs into {after}"


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_count_follows_the_archetypes_own_rate(archetype: str) -> None:
    """One run every 23.5 bars for `spun`, every 19.9 for `sequential` -- the rate is the family's."""
    pool = load_devices(slice_name=_SLICE, archetype=archetype)
    spans = ((1, 30), (31, 60), (61, 90))
    wanted = round(90 / pool.bars_per_run)
    for seed in _SEEDS:
        _regs, devices = _drawn(archetype, seed, spans)
        assert 1 <= len(devices) <= wanted


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_a_piece_with_no_room_draws_no_device_rather_than_throwing(archetype: str) -> None:
    """Every region shorter than every shape. The answer is nothing, not a refusal and not a loop."""
    _regs, devices = _drawn(archetype, 1, ((1, 2), (3, 4), (5, 6)))
    assert devices == ()


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_the_draw_is_deterministic_for_a_seed(archetype: str) -> None:
    spans = ((1, 40), (41, 88))
    first = _drawn(archetype, 7, spans)[1]
    assert first == _drawn(archetype, 7, spans)[1]


@pytest.mark.parametrize("archetype", _ARCHETYPES)
def check_a_devices_positions_span_it_exactly(archetype: str) -> None:
    """`PlanDevice` checks this too; asserting it here is what proves the OFFSETS survived the move."""
    for seed in _SEEDS:
        _regs, devices = _drawn(archetype, seed, ((1, 40), (41, 88)))
        for device in devices:
            assert device.positions[0] == device.first_bar
            assert device.positions[-1] == device.last_bar
            assert all(a < b for a, b in zip(device.positions, device.positions[1:]))
