"""TRADE CELLS: a ground block realised as [entry][link][entry][link]..., and the far-point pile.

A trade cell is one statement and the free material after it. The ground block is the imitative
fabric itself, so its cells are where the subject keeps returning; the PILE is that same chain at
its densest -- entries one subject-length apart, BWV 802's bars 18-21.

**Where the pile sits, and why (session S2's re-derivation, 2026-09-19).** S0's T2 cannot settle
it: 27 of the slice's 43 piles are the movement's own EXPOSITION (a pile by construction in 27 of
29 works), and read against the 16 INTERIOR ones every station is at its own base rate -- far
point 2 observed against 1.27 expected. The placement law this engine inherited is
`climax_placement`'s, which names a stretto pile-up, a diminution wave and a raw density surge as
INTERCHANGEABLE devices for one placement, and T2 sees only the first. So the far point keeps the
pile because the engine owns ONE climax concept and the entry pile is the one of those three
devices it can state as an entry event -- the corpus permits it, and does not prescribe it. It is
also OPTIONAL: 18 of the 29 works carry no interior pile at all, and a plan whose exhibition
ledger owes the pile nothing places none.

The pile's SIZE is decided here too (`pile_size_for`), between two bounds its caller names: the
ledger's own floor -- the combinations it owes plus the arrival statement that opens them -- and
the capacity of the block that must hold them. The walk is conditioned on a block that can seat
the floor (`development_walk.pile_seats`); the corpus surplus above it takes the room the journey
leaves (#0505).
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from common.constants import MIN_EPISODE_BARS, SEED_FORM_PILE_SALT
from common.domain import (
    DevelopmentBlock,
    ExhibitionLedger,
    GROUND_DEVICES,
    ResolvedBrief,
)
from planner.development_links import LinkDraw, next_link, pile_sizes_interior

_FAR_POINT: str = "far_point"


@dataclass(frozen=True)
class TradeCell:
    """One statement and the episode after it. `link_bars` is 0 only inside a pile."""
    entry_bar: int
    link_bars: int

    def __post_init__(self) -> None:
        assert self.link_bars >= 0, f"cell at bar {self.entry_bar} has {self.link_bars} link bars"


def pile_entries_for(*, block: DevelopmentBlock, pile_size: int) -> int:
    """How many of this block's cells abut as a pile: the whole pile at the far point's ground
    block, none anywhere else. The far-point block's own arrival entry opens the pile."""
    if block.station != _FAR_POINT or block.device not in GROUND_DEVICES:
        return 0
    return pile_size if block.starts_on_arrival else 0


def draw_pile_size(*, slice_name: str, seed: int, floor: int, ceiling: int) -> int:
    """The pile's entry count, drawn from the slice's INTERIOR pile sizes and held between
    *floor* and *ceiling*.

    *floor* is the exhibition ledger's own requirement (its far-point combinations plus the
    arrival statement that opens the pile) and *ceiling* is what the block holding the pile can
    physically stack -- both feasibility bounds named by their caller, never numbers this module
    invents. The two are NOT symmetric in authority: the floor is owed and the walk is drawn until
    a block can seat it (`development_walk.pile_seats`), while the size ABOVE the floor is corpus
    flavour and takes the room it is given. Clamping it drops no certified combination, which is
    the only thing `_assert_fits` forbids trimming -- before #0505 the drawn surplus was refused
    outright and two fifths of the duetto's seeds did not compose."""
    assert ceiling >= floor, (
        f"a pile ceiling of {ceiling} under its floor of {floor}: the caller must refuse a block "
        f"that cannot seat what the exhibition owes, never hand this draw an empty range")
    sizes: dict[int, int] = pile_sizes_interior(slice_name=slice_name)
    order: list[int] = sorted(sizes)
    drawn: int = random.Random(seed + SEED_FORM_PILE_SALT).choices(
        order, weights=[sizes[n] for n in order])[0]
    return max(floor, min(drawn, ceiling))


def pile_size_for(
    *, brief: ResolvedBrief, blocks: tuple[DevelopmentBlock, ...], ledger: ExhibitionLedger,
    entry_bars: int,
) -> int:
    """The far-point pile's entry count, or 0 when this plan places no pile.

    The ledger's `pile_floor()` is 1 when it owes the pile nothing, and then there is NO pile --
    the corpus's majority case (18 of the 29 measured works carry no interior pile). A ledger that
    DOES owe pile combinations and a journey with no far-point ground block to hold them is a
    refusal naming the journey: a duetto without a tonal excursion cannot exhibit a climax.

    The size the corpus draws is held to that block's CAPACITY (#0505): the ledger's floor is
    owed and the walk was conditioned on seating it (`pile_seats`), but the surplus above the
    floor is flavour and takes the room the journey leaves it. Measured over the ten duetto seeds
    that refused, the ledger owed two entries every time and the draw wanted three or four."""
    floor: int = ledger.pile_floor()
    seat: DevelopmentBlock | None = next(
        (b for b in blocks
         if b.station == _FAR_POINT and b.device in GROUND_DEVICES and b.starts_on_arrival),
        None)
    assert seat is not None or floor == 1, (
        f"the exhibition owes {floor - 1} combination(s) at the far-point pile, and the journey "
        f"{'-'.join(brief.subject_key_path)} gives {brief.genre}'s development no far-point ground "
        f"block to stack them on (the piece never leaves home inside its development, or the far "
        f"point's block is a panel that could not be rotated). Widen `subject_key_path` or turn "
        f"off deploy_mirror_stretto -- never a dropped combination")
    if floor == 1 or seat is None:
        return 0
    capacity: int = (seat.bars - MIN_EPISODE_BARS) // entry_bars
    assert capacity >= floor, (
        f"the far-point block at bar {seat.start_bar} is {seat.bars} bars and seats {capacity} "
        f"entries of {entry_bars} above a {MIN_EPISODE_BARS}-bar episode, under the {floor} the "
        f"exhibition owes: `development_walk.pile_seats` conditions the walk on exactly this, so "
        f"a layout reaching here is a tiler or conditioning defect, not a short journey")
    return draw_pile_size(
        slice_name=brief.device_grammar, seed=brief.seed, floor=floor, ceiling=capacity)


def trade_cells(
    *,
    block: DevelopmentBlock,
    entry_bars: int,
    links: LinkDraw,
    rng: random.Random,
    pile_entries: int,
    floor: int,
) -> tuple[TradeCell, ...]:
    """The block's cells. The first *pile_entries* abut (link 0); every later cell draws its link.

    The LAST cell's link absorbs whatever is left, so a ground block always ENDS on an episode of
    at least *floor* bars -- the bar before the next boundary is episode-owned, which is what W3's
    seam pivot needs and what keeps two entries from abutting across a key change."""
    _assert_fits(block=block, entry_bars=entry_bars, pile_entries=pile_entries, floor=floor)
    end: int = block.start_bar + block.bars
    cells: list[TradeCell] = []
    bar: int = block.start_bar
    while bar + entry_bars + floor <= end:
        link: int = 0 if len(cells) < pile_entries else next_link(
            draw=links, rng=rng, floor=floor)
        if bar + entry_bars + link + entry_bars + floor > end:
            link = end - (bar + entry_bars)          # the last cell absorbs the remainder
            cells.append(TradeCell(entry_bar=bar, link_bars=link))
            break
        cells.append(TradeCell(entry_bar=bar, link_bars=link))
        bar += entry_bars + link
    assert cells, (
        f"the {block.device} block at bar {block.start_bar} ({block.bars} bars) held no trade cell")
    return tuple(cells)


def _assert_fits(
    *, block: DevelopmentBlock, entry_bars: int, pile_entries: int, floor: int,
) -> None:
    """A block too short for what it must hold is a refusal naming the fix, never a trimmed pile
    or a shortened link (L021)."""
    assert block.bars >= entry_bars + floor, (
        f"the {block.device} block at bar {block.start_bar} is {block.bars} bars and a trade cell "
        f"needs {entry_bars} (the subject) + {floor} (the shortest renderable episode): the "
        f"development span cannot carry this walk -- lengthen the body or widen the journey's "
        f"key-area spacing")
    assert block.bars >= pile_entries * entry_bars + floor, (
        f"the far-point pile owes {pile_entries} entries of {entry_bars} bars and the block at "
        f"bar {block.start_bar} is {block.bars} bars: a pile fills {pile_entries * entry_bars} "
        f"bars exactly and must still leave a {floor}-bar episode after it. Every entry here is "
        f"one the exhibition owes -- `draw_pile_size` has already given up its corpus surplus to "
        f"this block's capacity -- so lengthen the body or widen the far-point key area, never a "
        f"trimmed pile, which would now drop a certified combination")
