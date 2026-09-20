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

Between causes there is no entry.
"""
from __future__ import annotations

import random
from collections import Counter
from typing import Callable

from common.constants import (
    MIN_EPISODE_BARS,
    SEED_FORM_LINK_SALT,
    SEED_FORM_WALK_SALT,
)
from common.domain import (
    DevelopmentBlock,
    GROUND_DEVICE,
    DevelopmentPlan,
    EntryCause,
    ExhibitionLedger,
    GROUND_DEVICES,
    ResolvedBrief,
)
from planner.development_cells import TradeCell, draw_pile_size, pile_entries_for, trade_cells
from planner.development_grammar import bars_of_grammar, development_grammar
from planner.development_links import LinkDraw, draw_links
from planner.development_stations import far_point_bar, station_of, tonic_return_bar
from planner.development_walk import (
    WALK_ATTEMPTS_MAX,
    blocks_fit,
    draw_walk,
    exchange_panels,
    affordable_devices,
    has_ground,
    tile_development,
    tileable_bars,
)
from tracer import NULL_TRACER, Tracer


def plan_development(
    *,
    brief: ResolvedBrief,
    entry_bars: int,
    key_journey: list[tuple[int, str]],
    dev_start: int,
    recap_bar: int,
    ledger: ExhibitionLedger,
    cadence_bars: frozenset[int] = frozenset(),
    tracer: Tracer = NULL_TRACER,
) -> DevelopmentPlan:
    """The development's blocks and causes over `[dev_start, recap_bar - 1]`."""
    last_bar: int = recap_bar - 1
    assert last_bar - dev_start + 1 >= entry_bars + MIN_EPISODE_BARS, (
        f"the development span {dev_start}-{last_bar} is "
        f"{last_bar - dev_start + 1} bars and one trade cell needs {entry_bars} (the subject) + "
        f"{MIN_EPISODE_BARS} (the shortest renderable episode): this body is too short for an "
        f"imitative development -- lengthen it (GENRE_BARS_RANGE) or shorten the subject")
    blocks, devices, attempts = _blocks(
        brief=brief, key_journey=key_journey, dev_start=dev_start, last_bar=last_bar,
        entry_bars=entry_bars, min_exchange_panels=len(ledger.exchanges()),
        cadence_bars=cadence_bars, tracer=tracer)
    # ONE link stream per piece (A005): the blend's members are drawn from it and every cell's
    # link CONTINUES it, so the sequence of links is a function of the seed alone and cannot
    # correlate with the member draw.
    link_rng: random.Random = random.Random(brief.seed + SEED_FORM_LINK_SALT)
    links: LinkDraw = draw_links(slice_name=brief.device_grammar, rng=link_rng)
    pile_size: int = _pile_size(brief=brief, blocks=blocks, ledger=ledger)
    causes: tuple[EntryCause, ...] = _causes(
        blocks=blocks, entry_bars=entry_bars, links=links, rng=link_rng, pile_size=pile_size)
    _trace(tracer=tracer, devices=devices, blocks=blocks, links=links, pile_size=pile_size,
           causes=causes, attempts=attempts)
    return DevelopmentPlan(
        blocks=blocks, causes=causes, link_members=links.members,
        link_weights=links.weights, walk_attempts=attempts)


def _blocks(
    *, brief: ResolvedBrief, key_journey: list[tuple[int, str]], dev_start: int, last_bar: int,
    entry_bars: int, min_exchange_panels: int, cadence_bars: frozenset[int], tracer: Tracer,
) -> tuple[tuple[DevelopmentBlock, ...], tuple[str, ...], int]:
    """The CONDITIONED walk, tiled at the journey's arrivals and stamped with its stations.

    Three conditions, all properties of the DRAW rather than repairs of it: the walk must carry a
    ground block (the imitative fabric -- the grammar does not guarantee one), it must give the
    exhibition at least as many exchange-capable panels as it owes (W2 S4.1 -- the promoted
    inventions grammar yields 2.88 per walk at 45 target bars against a duetto's 3, so an
    unconditioned walk would refuse about half of all duetto seeds), and its tiling must leave
    every block able to hold a statement and an episode. Successive walks come from the ONE salted
    stream, so the accepted walk is still a function of the seed alone (A005)."""
    grammar = development_grammar(brief=brief)
    bars_of: Callable[[str], int] = bars_of_grammar(grammar=grammar)
    span: range = range(dev_start, last_bar + 1)
    boundaries: frozenset[int] = frozenset(b for b, _k in key_journey if b in span)
    far_point: int | None = far_point_bar(key_journey=key_journey, span=span)
    tonic_return: int = tonic_return_bar(key_journey=key_journey)
    minimum: int = entry_bars + MIN_EPISODE_BARS
    tileable: int = tileable_bars(
        first_bar=dev_start, last_bar=last_bar, boundaries=boundaries,
        cadence_bars=cadence_bars)
    rng: random.Random = random.Random(brief.seed + SEED_FORM_WALK_SALT)
    rejected: Counter = Counter()
    for attempt in range(1, WALK_ATTEMPTS_MAX + 1):
        devices: tuple[str, ...] = draw_walk(
            grammar=grammar, rng=rng, bars_of=bars_of,
            # Not `len(span)`: an interior cadence owns its bars and the blocks tile what is
            # left, so the walk is drawn against the bars it can actually occupy (#0490 made
            # that set non-empty for the invention), and it carries no more devices than that
            # many bars can be laid out as blocks (#0495).
            span_bars=tileable,
            max_devices=affordable_devices(
                tileable=tileable, segments=len(boundaries) + 1, minimum=minimum))
        if not has_ground(devices=devices):
            rejected["no ground block"] += 1
            continue
        if exchange_panels(devices=devices) < min_exchange_panels:
            rejected["too few exchange panels"] += 1
            continue
        tiled = tile_development(
            first_bar=dev_start, last_bar=last_bar, devices=devices, bars_of=bars_of,
            boundaries=boundaries, cadence_bars=cadence_bars, far_point=far_point,
            minimum=minimum, tracer=tracer)
        if tiled is None:
            rejected["the segments cannot carry this device count"] += 1
            continue
        assert blocks_fit(blocks=tiled, minimum=minimum), (
            f"the layout produced a block under {minimum} bars: "
            f"[{', '.join(f'{d}:{b}@{s}' for s, b, d in tiled)}]. development_tiler builds every "
            f"block at or above the bound, so this is a tiler defect")
        return tuple(
            DevelopmentBlock(
                start_bar=start, bars=bars, device=device,
                starts_on_arrival=start in boundaries,
                station=station_of(
                    start_bar=start, far_point=far_point, tonic_return=tonic_return))
            for start, bars, device in tiled), devices, attempt
    assert False, (
        f"{WALK_ATTEMPTS_MAX} walks of {grammar.type_name} over the {len(span)}-bar development "
        f"span {dev_start}-{last_bar} met none of the three conditions: the walk must carry a "
        f"{GROUND_DEVICE} ground block, every block must hold {entry_bars} "
        f"bar(s) of subject plus a {MIN_EPISODE_BARS}-bar episode, and the exhibition owes "
        f"{min_exchange_panels} exchange-capable panel(s). With {len(boundaries)} key arrival(s) "
        f"splitting the span this needs at least {minimum * (len(boundaries) + 1)} bars -- "
        f"lengthen the body (GENRE_BARS_RANGE), shorten the key path, or narrow the genre's "
        f"deploy_exchange. Never a shortened block (L021). Draws rejected: {dict(rejected)}")


def _pile_size(
    *, brief: ResolvedBrief, blocks: tuple[DevelopmentBlock, ...], ledger: ExhibitionLedger,
) -> int:
    """The far-point pile's entry count, or 0 when this plan places no pile.

    The ledger's `pile_floor()` is 1 when it owes the pile nothing, and then there is NO pile --
    the corpus's majority case (18 of the 29 measured works carry no interior pile). A ledger that
    DOES owe pile combinations and a journey with no far-point ground block to hold them is a
    refusal naming the journey: a duetto without a tonal excursion cannot exhibit a climax."""
    floor: int = ledger.pile_floor()
    seated: bool = any(
        b.station == "far_point" and b.device in GROUND_DEVICES and b.starts_on_arrival
        for b in blocks)
    assert seated or floor == 1, (
        f"the exhibition owes {floor - 1} combination(s) at the far-point pile, and the journey "
        f"{'-'.join(brief.subject_key_path)} gives {brief.genre}'s development no far-point ground "
        f"block to stack them on (the piece never leaves home inside its development, or the far "
        f"point's block is a panel that could not be rotated). Widen `subject_key_path` or turn "
        f"off deploy_mirror_stretto -- never a dropped combination")
    if floor == 1 or not seated:
        return 0
    return draw_pile_size(slice_name=brief.device_grammar, seed=brief.seed, floor=floor)


def _causes(
    *, blocks: tuple[DevelopmentBlock, ...], entry_bars: int, links: LinkDraw,
    rng: random.Random, pile_size: int,
) -> tuple[EntryCause, ...]:
    """One cause per entry, block by block, continuing the piece's one link stream."""
    out: list[EntryCause] = []
    previous_was_panel: bool = False
    for index, block in enumerate(blocks):
        if block.device in GROUND_DEVICES:
            out.extend(_ground_causes(
                block=block, index=index, entry_bars=entry_bars, links=links, rng=rng,
                pile_size=pile_size, after_panel=previous_was_panel))
            previous_was_panel = False
            continue
        assert block.bars >= entry_bars + MIN_EPISODE_BARS, (
            f"the {block.device} panel at bar {block.start_bar} is {block.bars} bars and must hold "
            f"the statement it departs from ({entry_bars}) plus its own episode "
            f"({MIN_EPISODE_BARS}): lengthen the body or widen the journey's key-area spacing")
        out.append(EntryCause(
            bar=block.start_bar,
            cause="arrival" if block.starts_on_arrival else "panel_start",
            block_index=index))
        previous_was_panel = True
    return tuple(out)


def _ground_causes(
    *, block: DevelopmentBlock, index: int, entry_bars: int, links: LinkDraw,
    rng: random.Random, pile_size: int, after_panel: bool,
) -> list[EntryCause]:
    """A ground block's trade cells, each with its cause."""
    piled: int = pile_entries_for(block=block, pile_size=pile_size)
    cells: tuple[TradeCell, ...] = trade_cells(
        block=block, entry_bars=entry_bars, links=links, rng=rng,
        pile_entries=piled, floor=MIN_EPISODE_BARS)
    out: list[EntryCause] = []
    for position, cell in enumerate(cells):
        out.append(EntryCause(
            bar=cell.entry_bar, block_index=index,
            cause=_ground_cause(position=position, block=block, piled=piled,
                                after_panel=after_panel)))
    return out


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
    *, tracer: Tracer, devices: tuple[str, ...], blocks: tuple[DevelopmentBlock, ...],
    links: LinkDraw, pile_size: int, causes: tuple[EntryCause, ...], attempts: int,
) -> None:
    """The WALK and the BLOCKS are traced apart, because only the first is the grammar's.

    Chaz reads `walk=` against the promoted grammar's own transitions -- an adjacency the corpus
    never carries is a defect. `blocks=` is that walk laid over the key journey, so two of its
    seams are NOT transitions and must not be read as one: where an arrival cuts a ground in two,
    and where a segment whose slice opens on a panel is given the ground its arrival is stated
    by."""
    walk: str = ", ".join(devices)
    members: str = ", ".join(
        f"{w} {p:.2f}" for w, p in zip(links.members, links.weights))
    pile_bar: int = next((c.bar for c in causes if c.cause == "pile"), 0)
    laid: str = ", ".join(f"{b.device}:{b.bars}@{b.start_bar}" for b in blocks)
    tracer.trace_decision(
        f"L1 Development: walk=[{walk}] attempts={attempts} links=[{members}] "
        f"pile={pile_size}@bar {pile_bar or '-'}")
    tracer.trace_decision(f"L1 Development blocks=[{laid}]")
    for cause in causes:
        block: DevelopmentBlock = blocks[cause.block_index]
        tracer.trace_decision(
            f"L2 Cause bar {cause.bar} {cause.cause} block={cause.block_index} "
            f"{block.device} station={block.station}")
