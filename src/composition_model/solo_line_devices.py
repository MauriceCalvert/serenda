"""Read the slice's promoted HARMONIC DEVICES and lay them on a drawn piece (R10 S10 wiring).

    draw_devices(rng=..., slice_name=..., archetype=..., regions=...) -> tuple[PlanDevice, ...]

`data/grammars/<slice>/devices.yaml`, promoted from the mine by a deliberate act and proved entry by
entry against its mined source by `tests/analysis/cello_prelude_grammar_test.py`. Every number there
is the `value` of a sourced entry, so this module reads `value` and nothing else, and checks every
leaf for type and arity at the seam.

THE PLACEMENT IS THE MEASUREMENT'S, NOT AN ASSUMPTION. S10.4 flagged where a run sits as the one
thing the reduction did not measure. It is measured now, and it refuses the obvious answer: a device
is a HARMONIC object, 14 of 19 lying inside ONE key region, and it is NOT a phrase object -- 1 of 19
fills a phase, 7 stay inside one, 4 begin where a phase begins. So a device is seated in a region
and the phrase tiling is not consulted. Aligning it to a phase would have been an authored constant
that the family refutes 1 in 19.

HOW MANY, AND WHY NOTHING IS REJECTED. The count is the archetype's own rate -- one run every 23.5
bars for `spun`, every 19.9 for `sequential` -- and the seats are enumerated BEFORE a shape is
drawn, so a draw cannot fail and be retried. A piece whose regions are all too short for any shape
simply carries fewer devices, and `drawn`/`wanted` says so rather than a rejection loop hiding it.
"""
from __future__ import annotations

import random
from typing import Any

from common.domain_devices import ArchetypeDevices, DeviceShape
from common.domain_model_parts import PlanDevice, PlanRegion
from composition_model.solo_line_slice import read_grammar

_FILE: str = "devices.yaml"
_VALUE: str = "value"
_PAIR_SEP: str = "+"
_SEQUENCE: str = "sequence"      # `PlanDevice`'s kind for a period-2 run (a `chain` holds one class)


def _leaf(doc: dict, *path: str) -> Any:
    """The `value` of the sourced entry at `path`, the file named in every failure."""
    node: Any = doc
    walked: list[str] = []
    for key in path:
        assert isinstance(node, dict) and key in node, (
            f"{_FILE}: no entry at {walked + [key]}; "
            f"{sorted(node)[:10] if isinstance(node, dict) else type(node).__name__}")
        node = node[key]
        walked.append(key)
    assert isinstance(node, dict) and _VALUE in node, (
        f"{_FILE}: {walked} is not a sourced entry (no `{_VALUE}`)")
    return node[_VALUE]


def _shape(raw: Any, *, archetype: str, index: int) -> DeviceShape:
    """One promoted shape row, checked at the seam so a malformed pool throws with its own key."""
    assert isinstance(raw, dict) and {"classes", "bars", "offsets"} <= set(raw), (
        f"{_FILE}: {archetype} shape {index} must carry classes, bars and offsets, got {raw!r}")
    classes = str(raw["classes"]).split(_PAIR_SEP)
    assert isinstance(raw["offsets"], list), f"{_FILE}: {archetype} shape {index} offsets are not a list"
    return DeviceShape(classes=tuple(classes), bars=int(raw["bars"]),
                       offsets=tuple(int(at) for at in raw["offsets"]))


def load_devices(*, slice_name: str, archetype: str) -> ArchetypeDevices:
    """One archetype's device pool and rate, from the slice's promoted grammar."""
    doc = read_grammar(slice_name=slice_name, name=_FILE)
    pool = _leaf(doc, "by_archetype", archetype, "layable_shapes")
    assert isinstance(pool, list), f"{_FILE}: by_archetype.{archetype}.layable_shapes is not a list"
    return ArchetypeDevices(
        archetype=archetype,
        bars_per_run=float(_leaf(doc, "by_archetype", archetype, "bars_per_run")),
        runs=int(_leaf(doc, "by_archetype", archetype, "runs")),
        shapes=tuple(_shape(raw, archetype=archetype, index=index) for index, raw in enumerate(pool)))


def _free(*, region: PlanRegion, shape: DeviceShape, taken: list[tuple[int, int]],
          pinned: frozenset[int]) -> list[int]:
    """Every first bar inside one region at which this shape fits, touches no device already laid,
    and covers no bar whose ROOT the architecture has already decided.

    `pinned` is `solo_line_walk_anchors.pinned_bars`, read and never re-derived. A run forces a link
    out of every bar it covers, so a bar narrowed to one root -- the cadence, the bar before it, the
    dominant block's first bar, a static pedal -- can honour that link only by luck, and the walk
    refuses the whole piece when it cannot. Seating around them is what makes a run drawable rather
    than a coin toss; S10.3b's own measurement -- a run lies inside ONE key region -- is the other
    half, and neither replaces the other."""
    last = region.last_bar - shape.bars + 1
    return [first for first in range(region.first_bar, last + 1)
            if not any(first <= end and start <= first + shape.bars - 1 for start, end in taken)
            and pinned.isdisjoint(range(first, first + shape.bars))]


def _seats(*, pool: ArchetypeDevices, regions: tuple[PlanRegion, ...], taken: list[tuple[int, int]],
           pinned: frozenset[int]) -> dict[DeviceShape, list[int]]:
    """Which shapes can still be seated, and where. Enumerated before anything is drawn."""
    out: dict[DeviceShape, list[int]] = {}
    for shape in pool.shapes:
        bars = [first for region in regions
                for first in _free(region=region, shape=shape, taken=taken, pinned=pinned)]
        if bars:
            out[shape] = bars
    return out


def _lay(*, shape: DeviceShape, first: int) -> PlanDevice:
    """One shape seated at a bar."""
    return PlanDevice(kind=_SEQUENCE, classes=shape.classes, first_bar=first,
                      last_bar=first + shape.bars - 1,
                      positions=tuple(first + at for at in shape.offsets))


def draw_devices(*, rng: random.Random, slice_name: str, archetype: str,
                 regions: tuple[PlanRegion, ...],
                 pinned: frozenset[int] = frozenset()) -> tuple[PlanDevice, ...]:
    """The piece's harmonic devices: whole shapes from the archetype's pool, seated inside key regions
    and clear of the bars the architecture has already pinned to a root.

    The shape is drawn from those that can still be seated, so the draw always lands; the pool holds
    a shape once per run that wrote it, so drawing uniformly from it draws in proportion to what the
    family wrote."""
    pool = load_devices(slice_name=slice_name, archetype=archetype)
    bars = regions[-1].last_bar
    wanted = max(1, round(bars / pool.bars_per_run))
    taken: list[tuple[int, int]] = []
    laid: list[PlanDevice] = []
    for _ in range(wanted):
        seats = _seats(pool=pool, regions=regions, taken=taken, pinned=pinned)
        if not seats:
            break
        shape = rng.choice(sorted(seats, key=lambda one: (one.bars, one.classes, one.offsets)))
        first = rng.choice(seats[shape])
        taken.append((first, first + shape.bars - 1))
        laid.append(_lay(shape=shape, first=first))
    return tuple(sorted(laid, key=lambda device: (device.first_bar, device.last_bar)))
