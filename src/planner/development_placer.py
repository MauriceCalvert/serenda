"""PLACE the development: the walk, its blocks, and a musical CAUSE for every entry.

This is W1's centre. The retired grid (`entry_planner_grid`) placed a statement every
(subject + MIN_EPISODE_BARS) bars from the end of the exposition to the recap, and the key
arrivals were then SNAPPED onto that grid (`entry_planner_alignment`) -- a clock, and a clock that
moved the journey to suit itself. Here the journey is fixed first and every entry has a reason:

  * a key-journey ARRIVAL establishes its new key with a statement in it;
  * a PANEL departs from a statement (`panel_start`) and the ground block after it lands on one
    (`panel_end`) -- a sequence goes somewhere and arrives;
  * the far point's ground block stacks the exhibition PILE, when the ledger owes it one;
  * the ground's remaining cells are TRADES, their links drawn from the corpus;
  * the tonic return takes the PERORATION (placed by `entry_planner_spans`, caused here).

Between causes there is no entry. WHERE each block goes and how long it runs is the conditioned
draw's (`development_draw`, the W1 layout settle); here each block is stamped with its journey
station and each of its cells given its cause.
"""
from __future__ import annotations

from common.constants import MIN_EPISODE_BARS
from common.domain import (
    DevelopmentBlock,
    DevelopmentPlan,
    EntryCause,
    ExhibitionLedger,
    GROUND_DEVICES,
    ResolvedBrief,
)
from planner.development_cells import TradeCell, pile_entries_for
from planner.development_draw import DevelopmentDraw, draw_development
from planner.development_stations import far_point_bar, station_of, tonic_return_bar
from tracer import NULL_TRACER, Tracer


def plan_development(
    *,
    brief: ResolvedBrief,
    entry_bars: int,
    key_journey: list[tuple[int, str]],
    dev_start: int,
    recap_bar: int,
    ledger: ExhibitionLedger,
    waves: tuple[int, ...],
    cadence_bars: frozenset[int] = frozenset(),
    tracer: Tracer = NULL_TRACER,
) -> DevelopmentPlan:
    """The development's blocks and causes over `[dev_start, recap_bar - 1]`.

    The conditioned draw (`development_draw`) lays the walk over the key areas and realises every
    block's cells; here each block is stamped with its journey STATION and each cell given its
    CAUSE. *waves* is the ledger's pile laid out in time (`pile_waves.pile_waves`)."""
    last_bar: int = recap_bar - 1
    assert last_bar - dev_start + 1 >= entry_bars + MIN_EPISODE_BARS, (
        f"the development span {dev_start}-{last_bar} is "
        f"{last_bar - dev_start + 1} bars and one trade cell needs {entry_bars} (the subject) + "
        f"{MIN_EPISODE_BARS} (the shortest renderable episode): this body is too short for an "
        f"imitative development -- lengthen it (GENRE_BARS_RANGE) or shorten the subject")
    drawn: DevelopmentDraw = draw_development(
        brief=brief, entry_bars=entry_bars, key_journey=key_journey, dev_start=dev_start,
        recap_bar=recap_bar, ledger=ledger, waves=waves, cadence_bars=cadence_bars)
    span: range = range(dev_start, recap_bar)
    far_point: int | None = far_point_bar(key_journey=key_journey, span=span)
    arrivals: frozenset[int] = frozenset(b for b, _k in key_journey if b in span)
    blocks: tuple[DevelopmentBlock, ...] = tuple(
        DevelopmentBlock(
            start_bar=start, bars=bars, device=device, starts_on_arrival=start in arrivals,
            station=station_of(start_bar=start, far_point=far_point,
                               tonic_return=tonic_return_bar(key_journey=key_journey)))
        for start, bars, device in drawn.blocks)
    causes: tuple[EntryCause, ...] = _causes(
        blocks=blocks, cells=drawn.cells, pile_size=drawn.pile_size)
    _trace(tracer=tracer, drawn=drawn, blocks=blocks, causes=causes, entry_bars=entry_bars)
    return DevelopmentPlan(
        blocks=blocks, causes=causes, link_members=drawn.links.members,
        link_weights=drawn.links.weights, walk_attempts=drawn.attempts,
        travel_bars=drawn.travel_bars)


def _causes(
    *, blocks: tuple[DevelopmentBlock, ...], cells: tuple[tuple[TradeCell, ...], ...],
    pile_size: int,
) -> tuple[EntryCause, ...]:
    """One cause per cell, block by block: a panel's one cell is the statement it departs from."""
    out: list[EntryCause] = []
    previous_was_panel: bool = False
    for index, (block, block_cells) in enumerate(zip(blocks, cells, strict=True)):
        if block.device in GROUND_DEVICES:
            piled: int = pile_entries_for(block=block, pile_size=pile_size)
            out.extend(
                EntryCause(bar=cell.entry_bar, block_index=index, cause=_ground_cause(
                    position=position, block=block, piled=piled, after_panel=previous_was_panel))
                for position, cell in enumerate(block_cells))
            previous_was_panel = False
            continue
        assert [cell.entry_bar for cell in block_cells] == [block.start_bar], (
            f"the {block.device} panel at bar {block.start_bar} carries entries "
            f"{[cell.entry_bar for cell in block_cells]}: a panel departs from ONE statement, "
            f"its first bar (development_ground.realise)")
        out.append(EntryCause(
            bar=block.start_bar,
            cause="arrival" if block.starts_on_arrival else "panel_start",
            block_index=index))
        previous_was_panel = True
    return tuple(out)


def _ground_cause(
    *, position: int, block: DevelopmentBlock, piled: int, after_panel: bool,
) -> str:
    """The cause of one ground cell: the block's first cell answers the arrival or the panel it
    follows; the pile's cells are the exhibition's; the rest are the fabric."""
    if position == 0 and block.starts_on_arrival:
        return "arrival"
    if position < piled:
        return "pile"
    if position == 0 and after_panel:
        return "panel_end"
    return "trade"


def _trace(
    *, tracer: Tracer, drawn: DevelopmentDraw, blocks: tuple[DevelopmentBlock, ...],
    causes: tuple[EntryCause, ...], entry_bars: int,
) -> None:
    """The WALK and the BLOCKS are traced apart, because only the first is the grammar's.

    Chaz reads `walk=` against the promoted grammar's own transitions -- an adjacency the corpus
    never carries is a defect. `blocks=` is that walk laid over the key journey, so two of its
    seams are NOT transitions and must not be read as one: where an arrival cuts a ground in two,
    and where an area whose slice opens on a panel is given the ground its arrival is stated by.
    The first line also carries every decision the draw took (D003): the attempts and what each
    rejected draw failed, each panel's drawn SPAN past its statement, each key area's panel
    QUOTA, the link blend, the pile and the RULER -- the W1 run against Bach's bound, and the
    journey's own run, named and never conditioned."""
    spans: str = ", ".join(
        f"{device}:{bars - entry_bars}"
        for device, bars in zip(drawn.devices, drawn.panel_bars) if device not in GROUND_DEVICES)
    members: str = ", ".join(
        f"{w} {p:.2f}" for w, p in zip(drawn.links.members, drawn.links.weights))
    pile_bar: int = next((c.bar for c in causes if c.cause == "pile"), 0)
    w1, bound, journey = drawn.ruler
    tracer.trace_decision(
        f"L1 Development: walk=[{', '.join(drawn.devices)}] attempts={drawn.attempts} "
        f"rejected={dict(drawn.rejected)} spans=[{spans}] quota={list(drawn.quotas)} "
        f"links=[{members}] pile={drawn.pile_size}@bar {pile_bar or '-'} "
        f"waves={list(drawn.pile_waves)} travel={list(drawn.travel_bars)} "
        f"ruler=W1 {w1}/{bound} journey {journey}")
    laid: str = ", ".join(f"{b.device}:{b.bars}@{b.start_bar}" for b in blocks)
    tracer.trace_decision(f"L1 Development blocks=[{laid}]")
    for cause in causes:
        block: DevelopmentBlock = blocks[cause.block_index]
        tracer.trace_decision(
            f"L2 Cause bar {cause.bar} {cause.cause} block={cause.block_index} "
            f"{block.device} station={block.station}")
