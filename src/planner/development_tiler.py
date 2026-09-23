"""Lay the walked devices over the development span, ARRIVAL SEGMENT by ARRIVAL SEGMENT.

**Why this is not the prelude's tiler (session S2, 2026-09-19).** W1 S4.2 specified
`device_schedule_geometry.tile` -- the prelude's own -- with the journey's arrivals as
`required_boundaries`. Measured against the promoted inventions grammar, that does not work, and
the reason is structural rather than a matter of degree:

  * `tile` allocates PROPORTIONALLY to each device's span over the whole run, so the ground
    (mined span 20 against a walk's ~30-bar target) takes two thirds of the development and the
    panels are compressed into the tail;
  * it then SPLITS a chunk wherever a required boundary falls, so an arrival inside the ground's
    chunk makes two ground blocks and an arrival in the tail makes a two-bar one;
  * every block must hold a statement and its episode, and the arrivals are fixed at least that
    far apart (`journey_bounds`), so a chunk edge between two arrivals needs that many bars on
    BOTH sides -- an eight-bar arrival gap admits exactly one edge.

With three arrivals and a five-device walk the edges cluster in one gap and no relaxation of the
free starts can fix it: 64 draws of invention C/1000 were rejected, every one for a two-bar block.
The prelude's tiler is proportional BECAUSE a prelude's journey is derived from its own walk; an
imitative journey is given, and proportion cannot respect a fixed point.

So the layout here is W1's brief in its own words: *"the walk sizes the PANELS -- the sequences,
modulate, pedal and solo blocks, spans from the mined `span_bars` spread -- and states one
GROUND block"* (the W1 layout settle, LS2, made that sentence true):

  * the DRAW sizes each panel -- its departing statement plus a span drawn from the slice's mined
    run-length histogram (`development_panels`), never the median and never a floor;
  * the SPREAD decides which key area holds which panels (`development_spread`: caps from the
    corpus, a divisor apportionment, contiguous walk slices);
  * the GROUND is sized by its CELLS, later (`development_ground`): every ground block but an
    area's last is one cell, and the area's last takes the remainder.

This module holds the geometry between them: the areas themselves (`segments_of`), and each area's
ordered items with the FIT check (`lay_out`). A panel never straddles an arrival, and every area
OPENS on a ground block -- so the far point, always an area's first bar, always opens on the
ground that stacks the pile. Nothing is repaired after the fact: a walk an area cannot hold is a
rejected DRAW.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import GROUND_DEVICE, GROUND_DEVICES
from planner.development_spread import slices


@dataclass(frozen=True)
class SegmentLayout:
    """One key area and its blocks in order: (device, bars), a GROUND's bars 0 until its cells
    size it (`development_ground.realise`)."""
    segment: range
    items: tuple[tuple[str, int], ...]


def segments_of(
    *,
    first_bar: int,
    last_bar: int,
    boundaries: frozenset[int],
    cadence_bars: frozenset[int] = frozenset(),
) -> list[range]:
    """The development span cut at its key arrivals: one segment per key area it touches.

    An INTERIOR CADENCE owns its own bars, so a segment stops at one and resumes after it -- the
    blocks tile what the cadences leave. Every imitative genre in the roster is continuous-flow
    (D017: the running surface spins through an arrival and only the final closes hard), so this
    is empty there; it is not a branch on a genre, it is the same rule reading an empty set."""
    free: list[int] = [
        bar for bar in range(first_bar, last_bar + 1) if bar not in cadence_bars]
    out: list[range] = []
    start: int | None = None
    previous: int | None = None
    for bar in free:
        if start is None:
            start = bar
        elif bar != previous + 1 or bar in boundaries:
            out.append(range(start, previous + 1))
            start = bar
        previous = bar
    if start is not None and previous is not None:
        out.append(range(start, previous + 1))
    return out


def ground_of(*, devices: tuple[str, ...]) -> str:
    """The ground device this walk states. `has_ground` has already refused a walk without one."""
    return next((d for d in devices if d in GROUND_DEVICES), GROUND_DEVICE)


def lay_out(
    *,
    segments: list[range],
    devices: tuple[str, ...],
    panel_bars: tuple[int, ...],
    quotas: list[int],
    minimum: int,
    far_point: int | None,
    pile_opener: int,
) -> tuple[SegmentLayout, ...] | None:
    """Each area's items, or None when an area cannot hold its slice.

    *quotas* are each area's panel count (`development_spread.apportion`), cut into contiguous
    walk slices by `development_spread.slices`; *panel_bars* are each walked device's drawn bars.
    An area whose slice is empty or opens on a panel is given the walk's ground first, so its
    arrival is stated by a trade cell and the panel departs from that statement. The FIT: an area
    holds its panels at their drawn bars, its opening ground at *pile_opener* bars at the far
    point (the pile the ledger owes and an episode) or `minimum` elsewhere, and every other ground
    at `minimum` -- a statement and the shortest renderable episode."""
    assert len(quotas) == len(segments), f"{len(quotas)} quotas for {len(segments)} key areas"
    ground: str = ground_of(devices=devices)
    out: list[SegmentLayout] = []
    for segment, cut in zip(segments, slices(devices=devices, quotas=quotas)):
        items: list[tuple[str, int]] = [(devices[p], panel_bars[p]) for p in cut]
        if not items or items[0][0] not in GROUND_DEVICES:
            items.insert(0, (ground, 0))
        grounds: int = sum(1 for device, _bars in items if device in GROUND_DEVICES)
        opener: int = pile_opener if segment.start == far_point else minimum
        if sum(bars for _d, bars in items) + opener + minimum * (grounds - 1) > len(segment):
            return None
        out.append(SegmentLayout(segment=segment, items=tuple(items)))
    assert far_point is None or any(layout.segment.start == far_point for layout in out), (
        f"the far point at bar {far_point} opens no key area {[s.start for s in segments]}: it is "
        f"an arrival, and every arrival begins an area whose first block is a ground")
    return tuple(out)
