"""THE GROUND, REALISED: each key area's blocks and their cells (W1 layout settle, LS2.3).

The layout (`development_tiler.lay_out`) has fixed each area's items in walk order -- panels at
their drawn bars, grounds unsized. Here the grounds take the rest of the area by their CELLS, in
order, so each block's size is what its cells hold and not an equal share of a residual:

  * a PANEL keeps its drawn bars. Its one cell is the statement it departs from, and that cell's
    link is the panel's own span -- the episode the device plays;
  * a GROUND that is not the area's last is ONE cell (or the far point's pile of n, abutting) and
    one drawn link, capped by the room that leaves every later ground its `minimum`
    (`development_cells.lead_cell`);
  * the area's LAST ground takes what remains, cells while another one fits
    (`development_cells.trade_cells`), so the area ends on an episode.

The link stream is the piece's one (`SEED_FORM_LINK_SALT`, A005), continued cell by cell.
"""
from __future__ import annotations

import random

from common.domain import GROUND_DEVICES
from planner.development_cells import TradeCell, lead_cell, trade_cells
from planner.development_links import LinkDraw
from planner.development_tiler import SegmentLayout


def realise(
    *,
    layouts: tuple[SegmentLayout, ...],
    entry_bars: int,
    links: LinkDraw,
    rng: random.Random,
    far_point: int | None,
    pile_size: int,
    floor: int,
    minimum: int,
) -> tuple[tuple[tuple[int, int, str], ...], tuple[tuple[TradeCell, ...], ...]]:
    """Every block as (start_bar, bars, device), and each block's cells, area by area."""
    blocks: list[tuple[int, int, str]] = []
    cells: list[tuple[TradeCell, ...]] = []
    for layout in layouts:
        grounds: list[int] = [
            i for i, (device, _bars) in enumerate(layout.items) if device in GROUND_DEVICES]
        room: int = len(layout.segment) - sum(bars for _device, bars in layout.items)
        bar: int = layout.segment.start
        for index, (device, bars) in enumerate(layout.items):
            if device not in GROUND_DEVICES:
                blocks.append((bar, bars, device))
                cells.append((TradeCell(entry_bar=bar, link_bars=bars - entry_bars),))
                bar += bars
                continue
            got: tuple[TradeCell, ...] = _ground(
                start_bar=bar, room=room, later=len(grounds) - 1 - grounds.index(index),
                piled=pile_size if bar == far_point else 0, entry_bars=entry_bars, links=links,
                rng=rng, floor=floor, minimum=minimum)
            size: int = sum(entry_bars + cell.link_bars for cell in got)
            blocks.append((bar, size, device))
            cells.append(got)
            room -= size
            bar += size
        assert bar == layout.segment.stop, (
            f"the key area {layout.segment.start}-{layout.segment.stop - 1} realised to bar {bar}: "
            f"its last ground takes the whole remainder, so this is a cell-sizing defect")
    return tuple(blocks), tuple(cells)


def _ground(
    *, start_bar: int, room: int, later: int, piled: int, entry_bars: int, links: LinkDraw,
    rng: random.Random, floor: int, minimum: int,
) -> tuple[TradeCell, ...]:
    """One ground block's cells: *later* grounds still to come in the area, *room* the bars the
    area's grounds have left, *piled* the pile it opens (0 for none)."""
    if later:
        entries: int = piled if piled else 1
        return lead_cell(
            start_bar=start_bar, room_max=room - entries * entry_bars - minimum * later,
            entries=entries, entry_bars=entry_bars, links=links, rng=rng, floor=floor)
    return trade_cells(
        start_bar=start_bar, bars=room, entry_bars=entry_bars, links=links, rng=rng,
        pile_entries=piled, floor=floor)
