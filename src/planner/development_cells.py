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

**A pile of n is n entries** (the W1 layout settle, LS2.3): the first n - 1 cells abut and the
n-th draws its link. Before the settle the n-th abutted too, so the next cell's entry landed on
the pile -- duetto G/1's traced `pile=3` sounded four entries at bars 28-31.

**A pile breaks into WAVES where time demands it** (operator ruling 2026-09-28, `pile_waves`):
each wave abuts as above, and every wave but the last closes on a floor-length episode, so no
stretto hands the next entry a whole claim or more of its follower. A one-wave pile is laid out
exactly as before.

**The cells SIZE the ground** (LS2.3). Inside a key area the panels keep their drawn bars and the
ground blocks share the rest by their cells: every ground block but the area's last is ONE cell
(`lead_cell` -- the arrival or trade statement, or the far point's pile, and one drawn link capped
by the room that leaves each later ground its minimum), and the area's LAST ground holds cells
while another one fits (`trade_cells`). A draw that leaves no room for another cell ENDS the
block, and that cell's link is the remainder -- one undrawn remainder per AREA, where the retired
equal split left one per block and `trade_cells` drew a link and then overwrote it.

The pile's SIZE is decided here too (`pile_size_for`), between two bounds its caller names: the
ledger's own floor -- the combinations it owes plus the arrival statement that opens them -- and
the capacity the far point's key area leaves. The layout's fit check seats the floor
(`development_tiler.lay_out`); the corpus surplus above it takes the room the journey leaves
(#0505).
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
from planner.development_tiler import SegmentLayout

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
    arrival statement that opens the pile) and *ceiling* is what the far point's key area can
    physically stack -- both feasibility bounds named by their caller, never numbers this module
    invents. The two are NOT symmetric in authority: the floor is owed and the layout's fit check
    seats it (`development_tiler.lay_out`), while the size ABOVE the floor is corpus flavour and
    takes the room it is given. Clamping it drops no certified combination, which is the only
    thing `_assert_fits` forbids trimming -- before #0505 the drawn surplus was refused outright
    and two fifths of the duetto's seeds did not compose. The floor never exceeds the slice's
    largest pile: the ledger caps it there and lets the rest travel (ruling 2026-09-28)."""
    assert ceiling >= floor, (
        f"a pile ceiling of {ceiling} under its floor of {floor}: the caller must refuse a block "
        f"that cannot seat what the exhibition owes, never hand this draw an empty range")
    sizes: dict[int, int] = pile_sizes_interior(slice_name=slice_name)
    assert floor <= max(sizes), (
        f"a pile floor of {floor} above the {slice_name} slice's largest interior pile, "
        f"{max(sizes)}: `exhibition_ledger.ledger_for` caps the pile at exactly that and sends the "
        f"rest travelling, so this ledger was built against another cap")
    order: list[int] = sorted(sizes)
    drawn: int = random.Random(seed + SEED_FORM_PILE_SALT).choices(
        order, weights=[sizes[n] for n in order])[0]
    return max(floor, min(drawn, ceiling))


def pile_size_for(
    *, brief: ResolvedBrief, layouts: tuple[SegmentLayout, ...], far_point: int | None,
    ledger: ExhibitionLedger, waves: tuple[int, ...], entry_bars: int, minimum: int,
) -> int:
    """The far-point pile's entry count, or 0 when this plan places no pile.

    The ledger's `pile_floor()` is 1 when it owes the pile nothing, and then there is NO pile --
    the corpus's majority case (18 of the 29 measured works carry no interior pile). A ledger that
    DOES owe pile combinations and a journey with no far point to hold them is a refusal naming the
    journey: a duetto without a tonal excursion cannot exhibit a climax.

    The CAPACITY is what the far point's key area leaves the pile: its bars, less its panels, less
    a `minimum` for every later ground, less the episode each of the pile's waves must still run
    (`pile_waves`; one wave, one episode, for a pile that runs back to back)."""
    floor: int = ledger.pile_floor()
    assert sum(waves) == floor, (
        f"pile waves {list(waves)} seat {sum(waves)} entries against this ledger's floor of "
        f"{floor}: they must be `pile_waves.pile_waves` of the same ledger")
    if floor == 1:
        return 0
    seat: SegmentLayout | None = next(
        (layout for layout in layouts if layout.segment.start == far_point), None)
    assert seat is not None, (
        f"the exhibition owes {floor - 1} combination(s) at the far-point pile, and the journey "
        f"{'-'.join(brief.subject_key_path)} gives {brief.genre}'s development no far point to "
        f"stack them on (the piece never leaves home inside its development). Widen "
        f"`subject_key_path` or turn off deploy_mirror_stretto -- never a dropped combination")
    panels: int = sum(bars for device, bars in seat.items if device not in GROUND_DEVICES)
    grounds: int = sum(1 for device, _bars in seat.items if device in GROUND_DEVICES)
    capacity: int = (
        len(seat.segment) - panels - minimum * (grounds - 1)
        - MIN_EPISODE_BARS * len(waves)) // entry_bars
    assert capacity >= floor, (
        f"the far point's key area at bar {far_point} ({len(seat.segment)} bars, {panels} of them "
        f"panels) seats {capacity} entries of {entry_bars} in {len(waves)} wave(s), under the "
        f"{floor} the exhibition owes: the layout's fit check seats exactly this, so reaching here "
        f"is a tiler defect")
    return draw_pile_size(
        slice_name=brief.device_grammar, seed=brief.seed, floor=floor, ceiling=capacity)


def lead_cell(
    *, start_bar: int, room_max: int, waves: tuple[int, ...], entry_bars: int, links: LinkDraw,
    rng: random.Random, floor: int,
) -> tuple[TradeCell, ...]:
    """A ground block that is not its area's last: ONE cell -- or the far point's pile, in its
    *waves* -- and one link. The link is drawn and capped by *room_max*, the room that leaves every
    later ground its minimum: a long draw fills the room and is not redrawn. When the room admits
    only the floor, nothing is drawn."""
    assert waves and all(entries >= 1 for entries in waves), (
        f"a lead cell at bar {start_bar} with waves {list(waves)}: one cell is the wave (1,)")
    assert room_max >= floor, (
        f"the ground block at bar {start_bar} has {room_max} bar(s) of room for its link, under "
        f"the {floor}-bar floor: the layout's fit check seats this, so it is a tiler defect")
    link: int = floor if room_max == floor else min(
        next_link(draw=links, rng=rng, floor=floor), room_max)
    piled, bar = _piled(start_bar=start_bar, waves=waves, entry_bars=entry_bars, floor=floor)
    return (*piled, TradeCell(entry_bar=bar, link_bars=link))


def trade_cells(
    *,
    start_bar: int,
    bars: int,
    entry_bars: int,
    links: LinkDraw,
    rng: random.Random,
    pile: tuple[int, ...],
    floor: int,
) -> tuple[TradeCell, ...]:
    """An area's LAST ground block: cells while another one fits. A pile abuts every entry of each
    wave but the pile's last, which starts the loop; every later cell draws its link, and a draw
    that leaves no room for another cell ENDS the block with the remainder as its link -- so a
    ground block always ENDS on an episode of at least *floor* bars, the bar before the next
    boundary is episode-owned (W3's seam pivot), and two entries never abut across a key change.
    Where the room admits only one value, nothing is drawn."""
    _assert_fits(start_bar=start_bar, bars=bars, entry_bars=entry_bars, pile=pile, floor=floor)
    end: int = start_bar + bars
    cells, bar = _piled(start_bar=start_bar, waves=pile, entry_bars=entry_bars, floor=floor)
    while True:
        room: int = end - bar - entry_bars
        if room < entry_bars + 2 * floor:
            cells.append(TradeCell(entry_bar=bar, link_bars=room))
            return tuple(cells)
        drawn: int = next_link(draw=links, rng=rng, floor=floor)
        if drawn > room - entry_bars - floor:
            cells.append(TradeCell(entry_bar=bar, link_bars=room))
            return tuple(cells)
        cells.append(TradeCell(entry_bar=bar, link_bars=drawn))
        bar += entry_bars + drawn


def _piled(
    *, start_bar: int, waves: tuple[int, ...], entry_bars: int, floor: int,
) -> tuple[list[TradeCell], int]:
    """Every cell of a pile but its LAST, and the bar that last one enters on. A wave's entries
    abut; every wave but the last closes on a *floor*-bar episode (`pile_waves`, operator ruling
    2026-09-28); the pile's last entry is the caller's, which draws its link. A pile of one wave
    abuts n - 1 cells exactly as it always did, and no pile (`()`) is no cell."""
    closing: list[int] = [
        floor if k == entries - 1 else 0 for entries in waves for k in range(entries)]
    cells: list[TradeCell] = []
    bar: int = start_bar
    for link in closing[:-1]:
        cells.append(TradeCell(entry_bar=bar, link_bars=link))
        bar += entry_bars + link
    return cells, bar


def _assert_fits(
    *, start_bar: int, bars: int, entry_bars: int, pile: tuple[int, ...], floor: int,
) -> None:
    """A block too short for what it must hold is a refusal naming the fix, never a trimmed pile
    or a shortened link (L021)."""
    assert bars >= entry_bars + floor, (
        f"the ground block at bar {start_bar} is {bars} bars and a trade cell needs {entry_bars} "
        f"(the subject) + {floor} (the shortest renderable episode): the development span cannot "
        f"carry this walk -- lengthen the body or widen the journey's key-area spacing")
    assert bars >= sum(pile) * entry_bars + floor * len(pile), (
        f"the far-point pile owes {sum(pile)} entries of {entry_bars} bars in waves {list(pile)} "
        f"and the block at bar {start_bar} is {bars} bars: a pile fills {sum(pile) * entry_bars} "
        f"bars exactly and must still leave a {floor}-bar episode after each wave. Every entry "
        f"here is one the exhibition owes -- `draw_pile_size` has already given up its corpus "
        f"surplus to this area's capacity -- so lengthen the body or widen the far-point key area, "
        f"never a trimmed pile, which would now drop a certified combination")
