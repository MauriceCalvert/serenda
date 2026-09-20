"""The development's WALK and its TILING at the key journey's fixed points.

The prelude's walk derives its journey FROM the walk (a fifths chain at each `D.modulate`); the
imitative journey comes from the brief and is not a fifths chain, so the two are reconciled rather
than merged: the walk draws the devices, and the tiler is told the journey's arrival bars as
REQUIRED BOUNDARIES so every arrival begins a block. Both pieces are the prelude's own
(`device_schedule_walk.walk_schedule`), called unchanged; the LAYOUT is this package's own
(`development_tiler` -- the prelude's proportional tiler cannot respect a fixed journey).

The walk is CONDITIONED (`development_placer` draws until every condition holds, then refuses):
the exhibition needs at least as many exchange-capable panels as the ledger owes, the tiling must
leave every block able to hold a statement and an episode, and where the ledger owes far-point
pile combinations the block that opens the far point must be able to stack them. None is a repair
-- all are properties of the draw, tested before it is accepted.
"""
from __future__ import annotations

import random
from typing import Callable

from common.domain import EXCHANGE_DEVICES, GROUND_DEVICE, GROUND_DEVICES, PANEL_DEVICES
from planner.development_tiler import lay_out, segments_of
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from device_schedule.device_schedule_walk import MAX_DEVICES, walk_schedule
from planner.development_grammar import forbidden_openers
from tracer import NULL_TRACER, Tracer

# The conditioned draw's search cap. A design bound, not a musical number. Four conditions are
# imposed on the walk (planner.development_placer): it must carry a ground block, it must give the
# exhibition at least as many exchange-capable panels as the ledger owes, its tiling must leave
# every block able to hold a statement and an episode, and its far point must seat the pile the
# ledger owes there. The exchange one alone is met by about half of all walks on the promoted
# inventions grammar (2.88 per walk at 45 target bars against a duetto's 3), so a generous cap
# makes a refusal a real impossibility rather than an unlucky seed.
WALK_ATTEMPTS_MAX: int = 64

_CLOSE: str = "D.close"


def affordable_devices(*, tileable: int, segments: int, minimum: int) -> int:
    """The most devices a walk may carry and still have a LAYOUT (#0495).

    `development_tiler` gives every block at least `minimum` bars -- one subject statement plus
    the shortest renderable episode -- so `tileable // minimum` blocks is all the span can hold.
    Devices are not the only blocks: a segment the walk's own devices do not reach still gets a
    ground block of its own, and in the worst case (every device landing in one segment) that is
    `segments - 1` of them. What is left is the device budget.

    This bites only when `minimum` outgrows the grammar's MINED device spans. The inventions
    grammar was measured on subjects of one and two bars, where a device costs about 3 bars and
    the budget is roughly twice what a walk draws; with a 4-bar subject every block costs 6 while
    the walk still adds a device every 3 bars, so it over-populates two to one at every length and
    every draw is refused. Capping the draw is not a shortened block (L021) -- the walk stops
    earlier, and the GROUND takes the bars it would have filled, which is what a ground is."""
    return max(1, tileable // minimum - (segments - 1))


def draw_walk(
    *,
    grammar: ScheduleGrammar,
    rng: random.Random,
    span_bars: int,
    bars_of: Callable[[str], int],
    max_devices: int = MAX_DEVICES,
) -> tuple[str, ...]:
    """ONE walk of the grammar over the development span. `D.close` is removed: the close engine
    appends the final past the body, so it is never a development block."""
    assert span_bars >= 1, f"a development span of {span_bars} bars cannot be walked"
    drawn: list[str] = walk_schedule(
        grammar, rng=rng, target_bars=span_bars, bars_of=bars_of,
        forbid_start=forbidden_openers(grammar=grammar), max_devices=max_devices)
    return tuple(d for d in drawn if d != _CLOSE)


def has_ground(*, devices: tuple[str, ...]) -> bool:
    """Whether this walk carries the GROUND -- the imitative fabric itself, the block the trade
    cells live in. The promoted grammar does not guarantee it (`D.sequence.down D.modulate` is a
    legal walk of the inventions grammar), and `D.imitate`, though ground-class, is a per-bar
    point with a mined span of one bar and cannot hold a cell. So a groundless walk is a REJECTED
    DRAW, not a defect in the grammar."""
    return GROUND_DEVICE in devices


def exchange_panels(*, devices: tuple[str, ...]) -> int:
    """How many of these devices can exhibit a voice exchange: a two-voice MOVING panel. A pedal
    holds its bass and a solo sounds one voice, so neither counts (W2 S4.1's host set)."""
    return sum(1 for d in devices if d in EXCHANGE_DEVICES)


def pile_seats(
    *, blocks: tuple[tuple[int, int, str], ...], far_point: int, needs_bars: int,
) -> bool:
    """Whether the far point opens on a GROUND block long enough to stack the pile the exhibition
    owes there -- its combinations, the arrival statement that opens them, and the episode that
    must still follow the pile (`development_cells._assert_fits`).

    The pile is the one requirement the LEDGER makes of the layout, and before #0505 nothing
    tested it: the walk was accepted on the other three conditions and the pile discovered
    afterwards whether the block that happened to land on the far point could hold it. On a
    five-key journey that block is routinely three or four bars, and the duetto refused two fifths
    of its seeds. Only what the ledger OWES is conditioned here -- the corpus surplus above it is
    clamped to the block instead (`development_cells.draw_pile_size`), because a flavour draw may
    not overrule the journey."""
    return any(
        start == far_point and device in GROUND_DEVICES and bars >= needs_bars
        for start, bars, device in blocks)


def blocks_fit(*, blocks: tuple[tuple[int, int, str], ...], minimum: int) -> bool:
    """Whether every laid-out block can hold what it must: one statement and one renderable
    episode.

    A ground block that cannot is a trade cell with no link; a panel that cannot is a sequence
    with nothing to depart from. Both are the same bound, so it is one number. The layout builds
    every block at or above it, so this is the assertion that says so, not a filter."""
    return all(bars >= minimum for _start, bars, _device in blocks)


def tileable_bars(
    *,
    first_bar: int,
    last_bar: int,
    boundaries: frozenset[int],
    cadence_bars: frozenset[int],
) -> int:
    """How many bars of `[first_bar, last_bar]` the BLOCKS actually get.

    An interior cadence owns its own bars, so the span the walk is drawn against is not the span
    itself -- it is what `segments_of` leaves, the very bars `lay_out` will fill. Read off that
    same function so the walk cannot be sized against a denominator the tiler does not use: a
    walk drawn for the raw span carries one device too many and is refused every time, which is
    what a 4-bar subject over a carried-cadence genre hit (all 64 draws rejected). Before #0490
    every imitative genre was continuous-flow and the two numbers were equal, which is why this
    went unnoticed."""
    return sum(len(segment) for segment in segments_of(
        first_bar=first_bar, last_bar=last_bar, boundaries=boundaries,
        cadence_bars=cadence_bars))


def tile_development(
    *,
    first_bar: int,
    last_bar: int,
    devices: tuple[str, ...],
    bars_of: Callable[[str], int],
    boundaries: frozenset[int],
    cadence_bars: frozenset[int],
    far_point: int | None,
    minimum: int,
    tracer: Tracer = NULL_TRACER,
) -> tuple[tuple[int, int, str], ...] | None:
    """The walked devices laid over [first_bar, last_bar], or None when this walk does not fit.

    `planner.development_tiler` does the laying out -- per ARRIVAL SEGMENT, panels at their mined
    spans, the ground taking the residual -- because the prelude's proportional tiler cannot
    respect a journey it did not derive (that module's header carries the measurement). Then one
    rule of this module's own: when a PANEL begins at the far point it is rotated behind the block
    that follows, so a GROUND block opens there and the exhibition pile has entries to stack.

    None is a rejected DRAW, not a fault: the caller draws again and refuses only after
    WALK_ATTEMPTS_MAX (L021 -- a different walk, never a shortened block)."""
    assert first_bar <= last_bar, f"empty development span {first_bar}-{last_bar}"
    for bar in sorted(boundaries):
        assert first_bar <= bar <= last_bar, (
            f"key arrival at bar {bar} is outside the development span {first_bar}-{last_bar}: "
            f"the journey's arrival jitter reserves the exposition and the tonic return "
            f"(key_planner_arrival_jitter), so the placer is never handed one that does not")
    laid = lay_out(
        segments=segments_of(
            first_bar=first_bar, last_bar=last_bar, boundaries=boundaries,
            cadence_bars=cadence_bars),
        devices=devices, bars_of=bars_of, minimum=minimum)
    if laid is None:
        return None
    return _rotate_panel_off_far_point(
        blocks=list(laid), far_point=far_point, boundaries=boundaries, tracer=tracer)


def _rotate_panel_off_far_point(
    *,
    blocks: list[tuple[int, int, str]],
    far_point: int | None,
    boundaries: frozenset[int],
    tracer: Tracer,
) -> tuple[tuple[int, int, str], ...]:
    """When a PANEL begins at the far point, swap it with the block that follows so a GROUND block
    opens there instead -- the exhibition pile stacks ENTRIES, and only a ground block carries
    them. Both keep their spans; only the order changes.

    The swap is taken ONLY inside one arrival segment: the second block's start moves by the
    difference of the two spans, and moving it across a key arrival would leave that arrival
    inside a block with no entry to state it. A segment holds no arrival but its first bar, so
    the test is that the block after the far point does not itself begin one."""
    if far_point is None:
        return tuple(blocks)
    index: int = next(
        (i for i, (start, _bars, dev) in enumerate(blocks)
         if start == far_point and dev in PANEL_DEVICES), -1)
    if index < 0 or index + 1 >= len(blocks) or blocks[index + 1][0] in boundaries:
        return tuple(blocks)
    panel_bars, panel_dev = blocks[index][1], blocks[index][2]
    next_bars, next_dev = blocks[index + 1][1], blocks[index + 1][2]
    blocks[index] = (far_point, next_bars, next_dev)
    blocks[index + 1] = (far_point + next_bars, panel_bars, panel_dev)
    tracer.trace_decision(
        f"L2 Far point bar {far_point} opened on {panel_dev}; rotated behind {next_dev} "
        f"so the pile has a ground block")
    return tuple(blocks)
