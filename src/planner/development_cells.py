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
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from common.constants import SEED_FORM_PILE_SALT
from common.domain import DevelopmentBlock, GROUND_DEVICES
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


def draw_pile_size(*, slice_name: str, seed: int, floor: int) -> int:
    """The pile's entry count, drawn from the slice's INTERIOR pile sizes and held to *floor*.

    *floor* is the exhibition ledger's own requirement (its far-point combinations plus the
    arrival statement that opens the pile) -- a feasibility bound named by its caller, never a
    number this module invents."""
    sizes: dict[int, int] = pile_sizes_interior(slice_name=slice_name)
    order: list[int] = sorted(sizes)
    drawn: int = random.Random(seed + SEED_FORM_PILE_SALT).choices(
        order, weights=[sizes[n] for n in order])[0]
    return max(floor, drawn)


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
        f"bars exactly and must still leave a {floor}-bar episode after it. Lengthen the body or "
        f"widen the far-point key area -- never a trimmed pile, which would drop a certified "
        f"combination the exhibition owes")
