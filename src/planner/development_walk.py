"""The development's WALK: one draw of it, and the tests a draw must pass.

The prelude's walk derives its journey FROM the walk (a fifths chain at each `D.modulate`); the
imitative journey comes from the brief and is not a fifths chain, so the two are reconciled rather
than merged: the walk draws the devices, and the layout is told the journey's arrival bars as
REQUIRED BOUNDARIES so every arrival begins a key area. The walk is the prelude's own
(`device_schedule_walk.walk_schedule`), called unchanged; the LAYOUT is this package's own
(`development_spread` and `development_tiler` -- the prelude's proportional tiler cannot respect
a fixed journey).

The walk is CONDITIONED (`development_draw` draws until every condition holds, then refuses): it
must carry a ground block, give the exhibition at least as many exchange-capable panels as the
ledger owes, be seated by the key areas, fit each area with the pile the far point owes, and
leave no W1 run of equal gaps above Bach's bound. None is a repair -- all are properties of the
draw, tested before it is accepted. The first two live here; the rest are the layout's and the
ruler's.
"""
from __future__ import annotations

import random
from typing import Callable

from common.domain import EXCHANGE_DEVICES, GROUND_DEVICE
from planner.development_tiler import segments_of
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from device_schedule.device_schedule_walk import MAX_DEVICES, walk_schedule
from planner.development_grammar import forbidden_openers

# The conditioned draw's search cap. A design bound, not a musical number. Five conditions are
# imposed on each draw (planner.development_draw); the exchange one alone is met by about half of
# all walks on the promoted inventions grammar (2.88 per walk at 45 target bars against a duetto's
# 3), so a generous cap makes a refusal a real impossibility rather than an unlucky seed. The
# attempt count is traced (`L1 Development: attempts=`), and in the layout settle's paper model
# raising the cap to 256 rescued none of the settle's refusals: every one is geometric.
WALK_ATTEMPTS_MAX: int = 64

_CLOSE: str = "D.close"


def affordable_devices(*, tileable: int, segments: int, minimum: int) -> int:
    """The most devices a walk may carry and still have a LAYOUT (#0495).

    The layout gives every block at least `minimum` bars -- one subject statement plus the
    shortest renderable episode -- so `tileable // minimum` blocks is all the span can hold.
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


def tileable_bars(
    *,
    first_bar: int,
    last_bar: int,
    boundaries: frozenset[int],
    cadence_bars: frozenset[int],
) -> int:
    """How many bars of `[first_bar, last_bar]` the BLOCKS actually get.

    An interior cadence owns its own bars, so the span the walk is drawn against is not the span
    itself -- it is what `segments_of` leaves, the very bars the layout will fill. Read off that
    same function so the walk cannot be sized against a denominator the layout does not use: a
    walk drawn for the raw span carries one device too many and is refused every time, which is
    what a 4-bar subject over a carried-cadence genre hit (all 64 draws rejected). Before #0490
    every imitative genre was continuous-flow and the two numbers were equal, which is why this
    went unnoticed."""
    return sum(len(segment) for segment in segments_of(
        first_bar=first_bar, last_bar=last_bar, boundaries=boundaries,
        cadence_bars=cadence_bars))
