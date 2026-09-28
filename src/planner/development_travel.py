"""THE TRAVELLING STRETTOS' HOSTS (operator ruling 2026-09-28, cap and spread).

The far-point pile holds at most Bach's interior pile size; the strettos past it are still
exhibited once each, on development entries in OTHER keys, so the devices travel instead of
circling in one (blind Bob on duetto D/37: seven same-key statements, "twelve bars go nowhere").

A host is a development entry that may carry a stretto and is not the pile's: a trade or
panel-end cell of a ground block, or a panel's departure statement -- never an arrival, where a
stretto has no independent bass to plant the new key's root (W2 S4.3), and never a cell of the far
point's own key area. The choice is a rule, not a clock (L028): key areas are visited in journey
order, the MIDDLE areas first, then the return, then the home area -- so a travelling stretto
sounds between the first arrival and the close before it crowds the peroration's stretto or
precedes the inversion -- one host per area per pass. Inside an area a ground cell comes before a
panel's departure, since a ground cell hands its overhang to its own link while a departure would
cut into the panel the exhibition's exchange rides; earlier bars first.

`development_draw` refuses a walk that cannot seat every travelling stretto and the placer hands
the chosen bars to `DevelopmentPlan.travel_bars`, so both read this one rule (A007).
"""
from __future__ import annotations

from common.domain import GROUND_DEVICES
from planner.development_cells import TradeCell

_GROUND_CELL: int = 0
_PANEL_DEPARTURE: int = 1


def travel_hosts(
    *,
    blocks: tuple[tuple[int, int, str], ...],
    cells: tuple[tuple[TradeCell, ...], ...],
    arrivals: tuple[int, ...],
    far_point: int | None,
    pile_size: int,
    wanted: int,
) -> tuple[int, ...]:
    """The bars of up to *wanted* entries hosting the travelling strettos, in bar order -- fewer
    only when the development offers fewer, which the draw refuses. *arrivals* are the key arrivals
    inside the development, ascending; *blocks* and *cells* the draw's own, block by block."""
    if wanted == 0:
        return ()
    queues: dict[int, list[tuple[int, int]]] = {}
    for (start, _bars, device), block_cells in zip(blocks, cells, strict=True):
        for position, cell in enumerate(block_cells):
            rank: int | None = _host_rank(
                start=start, device=device, position=position, arrivals=arrivals,
                far_point=far_point, pile_size=pile_size)
            if rank is not None:
                queues.setdefault(_area_of(bar=cell.entry_bar, arrivals=arrivals), []).append(
                    (rank, cell.entry_bar))
    ordered: list[list[tuple[int, int]]] = [
        sorted(queues.get(area, [])) for area in _area_order(arrivals=arrivals, far_point=far_point)]
    chosen: list[int] = []
    while len(chosen) < wanted and any(ordered):
        for queue in ordered:
            if queue and len(chosen) < wanted:
                chosen.append(queue.pop(0)[1])
    return tuple(sorted(chosen))


def _host_rank(
    *, start: int, device: str, position: int, arrivals: tuple[int, ...], far_point: int | None,
    pile_size: int,
) -> int | None:
    """A cell's host rank, or None when it cannot host: an arrival, or one of the pile's cells."""
    if position == 0 and start in arrivals:
        return None
    if device not in GROUND_DEVICES:
        return _PANEL_DEPARTURE
    if start == far_point and position < pile_size:
        return None
    return _GROUND_CELL


def _area_of(*, bar: int, arrivals: tuple[int, ...]) -> int:
    """The key area *bar* lies in: 0 before the first arrival, n after the n-th."""
    return sum(1 for arrival in arrivals if arrival <= bar)


def _area_order(*, arrivals: tuple[int, ...], far_point: int | None) -> list[int]:
    """The areas that may host, in the order they are offered: the middle ones in journey order,
    then the return (the last), then the home area (the first). Never the far point's own."""
    last: int = len(arrivals)
    far: int | None = None if far_point is None else _area_of(bar=far_point, arrivals=arrivals)
    middle: list[int] = [area for area in range(1, last) if area != far]
    tail: list[int] = [area for area in (last, 0) if area != far and area not in middle]
    return middle + list(dict.fromkeys(tail))
