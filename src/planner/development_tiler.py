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
GROUND block"*. Each segment takes a share of the walked panels at their MINED spans, and the
ground takes what is left -- the residual, which is what a ground is, and what the mine reports it
as (`walk_panels.yaml`'s `ground_residual_bars`). A panel therefore never straddles an arrival and
never stretches past its mined span, and nothing is repaired after the fact: a walk whose panels a
segment cannot hold is a rejected DRAW.
"""
from __future__ import annotations

from typing import Callable

from common.domain import GROUND_DEVICE, GROUND_DEVICES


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
    bars_of: Callable[[str], int],
    minimum: int,
) -> tuple[tuple[int, int, str], ...] | None:
    """(start_bar, bars, device) over the whole span, or None when this walk does not fit.

    The walk's ORDER is preserved: each segment takes a CONTIGUOUS slice of it, so every
    block-to-block seam inside a segment is a transition the grammar actually mined. (The seams AT
    the segment boundaries are the key journey's, not the grammar's -- an arrival interrupts the
    chain, it does not follow from it.) Inside a segment the panels take their mined spans and the
    GROUND blocks share what is left; a segment whose slice opens on a panel is given the walk's
    ground device first where there is room, so the arrival is stated by a trade cell and the panel
    departs from that statement."""
    ground: str = ground_of(devices=devices)
    shares: list[int] = _devices_per_segment(
        segments=segments, devices=devices, bars_of=bars_of, minimum=minimum)
    if not shares:
        return None
    out: list[tuple[int, int, str]] = []
    taken: int = 0
    for segment, share in zip(segments, shares):
        filled = _fill(
            segment=segment, devices=devices[taken:taken + share], ground=ground,
            bars_of=bars_of, minimum=minimum)
        if filled is None:
            return None
        out.extend(filled)
        taken += share
    return tuple(out)


def _devices_per_segment(
    *,
    segments: list[range],
    devices: tuple[str, ...],
    bars_of: Callable[[str], int],
    minimum: int,
) -> list[int]:
    """A contiguous slice of the walk per segment, filled in order until the segment is full.

    Empty when the walk does not fit at all -- a rejected DRAW, never a dropped device."""
    shares: list[int] = [0] * len(segments)
    index: int = 0
    for position, device in enumerate(devices):
        while index < len(segments) and not _admits(
                segment=segments[index], devices=devices[position - shares[index]:position + 1],
                bars_of=bars_of, minimum=minimum):
            index += 1
        if index >= len(segments):
            return []
        shares[index] += 1
    return shares


def _admits(
    *,
    segment: range,
    devices: tuple[str, ...],
    bars_of: Callable[[str], int],
    minimum: int,
) -> bool:
    """Whether this segment can hold this slice: every block at or above `minimum`, and a ground
    block for the residual when the slice opens on a panel."""
    claimed: int = sum(
        max(minimum, bars_of(d)) if d not in GROUND_DEVICES else minimum for d in devices)
    opens_on_panel: bool = bool(devices) and devices[0] not in GROUND_DEVICES
    return claimed + (minimum if opens_on_panel else 0) <= len(segment)


def _fill(
    *,
    segment: range,
    devices: tuple[str, ...],
    ground: str,
    bars_of: Callable[[str], int],
    minimum: int,
) -> list[tuple[int, int, str]] | None:
    """One segment's blocks, or None when it cannot hold them.

    A segment under `minimum` cannot state the subject and run an episode, so it is a rejected
    LAYOUT. It arises only where an interior cadence chops the development into pieces -- which no
    continuous-flow genre does, and every imitative genre in the roster is one."""
    if len(segment) < minimum:
        return None
    laid: list[str] = list(devices)
    if not laid or laid[0] not in GROUND_DEVICES:
        laid = [ground, *laid]
    spans: list[int] = [
        0 if d in GROUND_DEVICES else max(minimum, bars_of(d)) for d in laid]
    grounds: list[int] = [i for i, d in enumerate(laid) if d in GROUND_DEVICES]
    residual: int = len(segment) - sum(spans)
    if residual < minimum * len(grounds):
        return None
    # The residual cut into as many equal parts as the segment has ground blocks. Written as
    # CUT POINTS rather than a quotient plus a remainder: every term is in bars, so there is no
    # modulus to justify, and the arithmetic says what it does -- divide this many bars among
    # these blocks.
    edges: list[int] = [residual * i // len(grounds) for i in range(len(grounds) + 1)]
    for order, index in enumerate(grounds):
        spans[index] = edges[order + 1] - edges[order]
    starts: list[int] = [segment.start]
    for span in spans[:-1]:
        starts.append(starts[-1] + span)
    assert sum(spans) == len(segment), (
        f"segment {segment.start}-{segment.stop - 1} laid out {sum(spans)} bars")
    return [(start, span, device) for start, span, device in zip(starts, spans, laid)]
