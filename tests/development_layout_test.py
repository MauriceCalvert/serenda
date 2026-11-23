"""The development's layout and its cells (fingerprints W1, the layout settle LS2).

A walked panel is its departing statement plus a DRAWN span; the SPREAD caps each key area from
the corpus and apportions the panels by the divisor rule; each area holds its contiguous walk slice
under the FIT check; and the ground blocks are sized by their CELLS -- every ground but an area's
last is one cell, and the last takes the remainder. Every fixture here is authored: duetto G/1's
and the sinfonia's key areas are LS6's own inputs, not read from a composed piece (E008), and the
corpus numbers are read from the committed `entry_spacing.yaml` through the loaders the engine
reads.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction

import pytest

from common.constants import JOURNEY_STATIONS, MIN_EPISODE_BARS
from common.domain import Combination, DevelopmentBlock, ExhibitionLedger, GROUND_DEVICES
from common.testing.dto_builders import a_brief
from planner.development_cells import (
    TradeCell,
    draw_pile_size,
    lead_cell,
    pile_entries_for,
    pile_size_for,
    trade_cells,
)
from planner.development_ground import realise
from planner.development_links import LinkDraw, load_link_populations, pile_sizes_interior
from planner.development_panels import PanelCorpus
from planner.development_spread import apportion, panel_caps, slices
from planner.development_layout_fit import fit_walk
from planner.development_stations import (
    far_point_bar,
    far_point_index,
    seam_station,
    station_of,
    tonic_return_bar,
)
from planner.development_tiler import SegmentLayout, lay_out, segments_of
from tests.genre_fixture import form_field

_SLICE: str = form_field(form="imitative", field="device_grammar")
# The two caps LS2.2 reads from `panel_layout.yaml`: no interior key area holds three sequences
# (fact 2, 0 of 174) and a work's opening home area holds at most one transition (fact 3). Only
# the caps are read by the spread; the spans here are the inventions' own histograms (fact 4).
_CORPUS: PanelCorpus = PanelCorpus(
    span_runs={"D.sequence.down": {3: 17, 4: 2, 5: 2}, "D.sequence.up": {3: 9, 4: 3},
               "D.modulate": {2: 2, 4: 1}, "D.pedal": {4: 1}, "D.solo": {1: 6, 2: 3}},
    area_max=2, home_max=1)
# A 1-bar subject: every block is at least its statement and the shortest renderable episode.
_MINIMUM: int = 1 + MIN_EPISODE_BARS
# Duetto G/1 (LS6): key areas 3/15, 18/7, 25/3, 28/10, 38/5; the far point at 28, where the
# ledger owes a pile of 3 (its opening ground needs 3 entries and an episode); the walk accepted
# at attempt 3, with its drawn spans 3, 3 and 4 past each panel's statement.
_G1_AREAS: list[range] = [range(3, 18), range(18, 25), range(25, 28), range(28, 38), range(38, 43)]
_G1_WALK: tuple[str, ...] = (
    "D.trade", "D.sequence.down", "D.imitate", "D.sequence.up", "D.modulate")
_G1_PANEL_BARS: tuple[int, ...] = (0, 4, 0, 4, 5)
_G1_FAR_POINT: int = 28
_G1_PILE: int = 3
_G1_OPENER: int = _G1_PILE * 1 + MIN_EPISODE_BARS


def _draw(values: list[int]) -> LinkDraw:
    """A one-member link draw whose every link is drawn from *values* (whole bars)."""
    return LinkDraw(members=("fixture",), weights=(1.0,), populations=(tuple(values),))


def _g1_caps(*, devices: tuple[str, ...] = _G1_WALK, opener: int = _G1_OPENER) -> list[int]:
    return panel_caps(segments=_G1_AREAS, devices=devices, far_point=_G1_FAR_POINT,
                      minimum=_MINIMUM, pile_opener=opener, corpus=_CORPUS)


def _g1_layouts() -> tuple[SegmentLayout, ...]:
    laid = lay_out(segments=_G1_AREAS, devices=_G1_WALK, panel_bars=_G1_PANEL_BARS,
                   quotas=[1, 1, 0, 1, 0], minimum=_MINIMUM, far_point=_G1_FAR_POINT,
                   pile_opener=_G1_OPENER)
    assert laid is not None, "duetto G/1's accepted walk no longer fits its key areas"
    return laid


# ---------------------------------------------------------------------------
# Segments
# ---------------------------------------------------------------------------


def check_segments_cut_at_every_arrival() -> None:
    assert segments_of(first_bar=3, last_bar=20, boundaries=frozenset({9, 15})) == [
        range(3, 9), range(9, 15), range(15, 21)]


def check_a_segment_stops_at_an_interior_cadence_and_resumes_after_it() -> None:
    """A cadence owns its own bars; the blocks tile what is left."""
    assert segments_of(
        first_bar=3, last_bar=14, boundaries=frozenset(),
        cadence_bars=frozenset({8, 9})) == [range(3, 8), range(10, 15)]


# ---------------------------------------------------------------------------
# The spread: caps, the divisor apportionment, the walk slices
# ---------------------------------------------------------------------------


def check_duetto_g1s_three_panels_go_one_to_each_seating_area() -> None:
    """The home area seats four of the smallest panels and is held to one; the far point's area
    seats one beside the pile; the 3- and 5-bar areas seat none. The caps sum to the three panels
    the walk carries, so the apportionment is forced -- one exchange per key area (LS6)."""
    caps = _g1_caps()
    assert caps == [1, 1, 0, 1, 0]
    assert apportion(segments=_G1_AREAS, caps=caps, panels=3) == [1, 1, 0, 1, 0]


def check_the_greedy_front_load_is_unreachable() -> None:
    """MUST REJECT: the retired greedy fill put 4 of duetto G/1's walked devices in the home area
    ([4, 1, 0, 0, 0]). The caps hold the home area to one panel and the areas to three in all, so
    a walk of four or five panels is a rejected draw, and no smaller walk puts a second panel at
    home or any area over its cap."""
    caps = _g1_caps()
    for panels in (4, 5):
        assert apportion(segments=_G1_AREAS, caps=caps, panels=panels) is None, panels
    for panels in (1, 2, 3):
        quotas = apportion(segments=_G1_AREAS, caps=caps, panels=panels)
        assert quotas is not None, panels
        assert quotas[0] <= _CORPUS.home_max, quotas
        assert all(q <= cap for q, cap in zip(quotas, caps)), (quotas, caps)


def check_the_pile_owed_at_the_far_point_shrinks_its_areas_cap() -> None:
    """The far point's opening ground holds the pile and its episode, so its 10 bars seat one
    panel beside it; owing no pile, the same area seats two -- the corpus's `area_max`."""
    assert _g1_caps(opener=_MINIMUM)[3] == 2
    assert _g1_caps()[3] == 1


def check_a_walk_whose_first_panel_is_not_a_sequence_gives_the_home_area_nothing() -> None:
    """Fact 3: after the exposition the home key holds no device of its own -- a sequence crossing
    into the first arrival is the one thing Bach puts there. Only the home area's cap changes."""
    for walk in (("D.trade", "D.modulate", "D.sequence.down"),
                 ("D.trade", "D.imitate", "D.pedal", "D.sequence.up"),
                 ("D.trade", "D.solo"), ("D.trade",)):
        caps = _g1_caps(devices=walk)
        assert caps[0] == 0, (walk, caps)
        assert caps[1:] == _g1_caps()[1:], (walk, caps)


def check_a_tie_goes_to_the_later_area() -> None:
    """Sinfonia C/1000's areas 7/7/6/3 with one panel: the two 7-bar areas tie and the later one
    takes it, leaning away from the home key Bach leaves empty. Invention C/1000's 10/7/7/4 with
    two: the home area takes the first, and the G/Dm tie at 7 goes to Dm."""
    sinfonia = [range(4, 11), range(11, 18), range(18, 24), range(24, 27)]
    caps = panel_caps(segments=sinfonia, devices=("D.trade", "D.sequence.down"), far_point=None,
                      minimum=_MINIMUM, pile_opener=_MINIMUM, corpus=_CORPUS)
    assert caps == [1, 1, 1, 0]
    assert apportion(segments=sinfonia, caps=caps, panels=1) == [0, 1, 0, 0]
    invention = [range(3, 13), range(13, 20), range(21, 28), range(29, 33)]
    walk = ("D.trade", "D.sequence.down", "D.sequence.up", "D.imitate")
    caps = panel_caps(segments=invention, devices=walk, far_point=None, minimum=_MINIMUM,
                      pile_opener=_MINIMUM, corpus=_CORPUS)
    assert caps == [1, 1, 1, 0]
    assert apportion(segments=invention, caps=caps, panels=2) == [1, 0, 1, 0]


def check_the_home_areas_panel_is_its_last_block() -> None:
    """When the home area's one panel fills its quota the pointer moves on, so every ground walked
    after it OPENS the next area: the home area's sequence is its last block, a transition ending
    on the bar before the first arrival. Leading grounds stay home; an area may take nothing."""
    cut = slices(devices=_G1_WALK, quotas=[1, 1, 0, 1, 0])
    assert [list(r) for r in cut] == [[0, 1], [2, 3], [], [4], []]
    walk = ("D.trade", "D.imitate", "D.sequence.down", "D.trade", "D.sequence.up")
    assert [list(r) for r in slices(devices=walk, quotas=[1, 1])] == [[0, 1, 2], [3, 4]]
    blocks, _cells = realise(
        layouts=_g1_layouts(), entry_bars=1, links=_draw([3]), rng=random.Random(0),
        far_point=_G1_FAR_POINT, pile=(_G1_PILE,), floor=MIN_EPISODE_BARS, minimum=_MINIMUM)
    home = [block for block in blocks if block[0] in _G1_AREAS[0]]
    assert home[-1] == (14, 4, "D.sequence.down"), home


def check_quotas_that_do_not_seat_the_walk_are_refused() -> None:
    """MUST REJECT: the slice rule cuts the walk the apportionment seated, never a different one."""
    with pytest.raises(AssertionError, match="do not seat the walk"):
        slices(devices=_G1_WALK, quotas=[1, 1, 0, 0, 0])


# ---------------------------------------------------------------------------
# The layout: each area's items and the fit check
# ---------------------------------------------------------------------------


def check_every_key_area_opens_on_a_ground_block() -> None:
    """So an arrival is stated by a trade cell and a panel departs from that statement: an area
    whose slice opens on a panel, or is empty, is given the walk's ground first; one that opens on
    a walked ground (G/1's `D.imitate`) keeps it."""
    assert [layout.items for layout in _g1_layouts()] == [
        (("D.trade", 0), ("D.sequence.down", 4)),
        (("D.imitate", 0), ("D.sequence.up", 4)),
        (("D.trade", 0),),
        (("D.trade", 0), ("D.modulate", 5)),
        (("D.trade", 0),),
    ]


def check_a_key_area_too_short_for_its_opening_ground_is_rejected() -> None:
    """MUST REJECT. A rejected DRAW, not a fault: the caller walks again, then refuses naming the
    areas. Such an area seats no panel either."""
    assert lay_out(segments=[range(3, 5)], devices=("D.trade",), panel_bars=(0,), quotas=[0],
                   minimum=4, far_point=None, pile_opener=4) is None
    assert panel_caps(segments=[range(3, 5)], devices=("D.trade", "D.sequence.up"),
                      far_point=None, minimum=4, pile_opener=4, corpus=_CORPUS) == [0]


def check_more_panels_than_the_key_areas_can_hold_is_rejected() -> None:
    """MUST REJECT, at both gates: the caps seat none of three panels in a 6-bar area, and quotas
    that force them in fail the fit check -- never a shortened panel (L021)."""
    walk = ("D.trade", "D.sequence.up", "D.modulate", "D.pedal")
    caps = panel_caps(segments=[range(3, 9)], devices=walk, far_point=None, minimum=4,
                      pile_opener=4, corpus=_CORPUS)
    assert apportion(segments=[range(3, 9)], caps=caps, panels=3) is None
    assert lay_out(segments=[range(3, 9)], devices=walk, panel_bars=(0, 4, 4, 5), quotas=[3],
                   minimum=4, far_point=None, pile_opener=4) is None


def _six_bar_panel_in_g1s_far_point_area(*, far_point: int | None) -> bool:
    return lay_out(segments=[range(28, 38)], devices=("D.trade", "D.sequence.down"),
                   panel_bars=(0, 6), quotas=[1], minimum=_MINIMUM, far_point=far_point,
                   pile_opener=_G1_OPENER) is not None


def check_the_far_points_area_must_seat_the_pile_beside_its_panel() -> None:
    """MUST REJECT. G/1's far-point area is 10 bars: a 6-bar panel fits beside a `minimum`
    opening ground, and not beside the 5-bar ground the owed pile of 3 needs."""
    assert _six_bar_panel_in_g1s_far_point_area(far_point=None)
    assert not _six_bar_panel_in_g1s_far_point_area(far_point=_G1_FAR_POINT)


def check_a_far_point_that_opens_no_key_area_is_refused() -> None:
    """MUST REJECT: the far point is an arrival, and every arrival begins an area."""
    with pytest.raises(AssertionError, match="opens no key area"):
        lay_out(segments=_G1_AREAS, devices=_G1_WALK, panel_bars=_G1_PANEL_BARS,
                quotas=[1, 1, 0, 1, 0], minimum=_MINIMUM, far_point=30, pile_opener=_MINIMUM)


# ---------------------------------------------------------------------------
# The ground realised: blocks sized by their cells
# ---------------------------------------------------------------------------


def check_the_areas_are_tiled_exactly_and_every_panel_keeps_its_drawn_bars() -> None:
    blocks, cells = realise(
        layouts=_g1_layouts(), entry_bars=1, links=_draw([3]), rng=random.Random(0),
        far_point=_G1_FAR_POINT, pile=(_G1_PILE,), floor=MIN_EPISODE_BARS, minimum=_MINIMUM)
    assert blocks[0][0] == 3 and blocks[-1][0] + blocks[-1][1] == 43, blocks
    for (start, bars, _d), (next_start, _b, _e) in zip(blocks, blocks[1:]):
        assert start + bars == next_start, blocks
    starts = {start for start, _bars, _device in blocks}
    assert all(area.start in starts for area in _G1_AREAS), blocks
    panels = [(bars, device) for _s, bars, device in blocks if device not in GROUND_DEVICES]
    assert panels == [(4, "D.sequence.down"), (4, "D.sequence.up"), (5, "D.modulate")]
    for (start, bars, device), block_cells in zip(blocks, cells):
        assert block_cells[0].entry_bar == start, (start, device, block_cells)
        assert sum(1 + cell.link_bars for cell in block_cells) == bars, (start, block_cells)


def check_a_ground_that_is_not_its_areas_last_is_one_cell() -> None:
    """Only the area's LAST ground holds cells while another fits: the first ground is its one
    statement and one drawn link, even with twelve bars of room, and the last takes the rest."""
    layout = SegmentLayout(segment=range(3, 23), items=(
        ("D.trade", 0), ("D.sequence.down", 4), ("D.trade", 0)))
    blocks, cells = realise(
        layouts=(layout,), entry_bars=1, links=_draw([2]), rng=random.Random(0), far_point=None,
        pile=(), floor=MIN_EPISODE_BARS, minimum=_MINIMUM)
    assert blocks == ((3, 3, "D.trade"), (6, 4, "D.sequence.down"), (10, 13, "D.trade"))
    assert cells[0] == (TradeCell(entry_bar=3, link_bars=2),)
    assert [cell.entry_bar for cell in cells[2]] == [10, 13, 16, 19]


def check_a_long_lead_draw_fills_its_room_and_leaves_the_later_ground_its_minimum() -> None:
    """A lead cell's link is capped by the room that leaves every later ground `minimum` bars: a
    14-bar draw takes the 12 it is given and is not redrawn, and the last ground is one cell."""
    layout = SegmentLayout(segment=range(3, 23), items=(
        ("D.trade", 0), ("D.sequence.down", 4), ("D.trade", 0)))
    blocks, cells = realise(
        layouts=(layout,), entry_bars=1, links=_draw([14]), rng=random.Random(0),
        far_point=None, pile=(), floor=MIN_EPISODE_BARS, minimum=_MINIMUM)
    assert blocks == ((3, 13, "D.trade"), (16, 4, "D.sequence.down"), (20, 3, "D.trade"))
    assert cells[0] == (TradeCell(entry_bar=3, link_bars=12),)
    assert cells[2] == (TradeCell(entry_bar=20, link_bars=MIN_EPISODE_BARS),)


# ---------------------------------------------------------------------------
# Trade cells and the pile
# ---------------------------------------------------------------------------


def _is_a_pile_of(*, n: int, cells: tuple[TradeCell, ...], entry_bars: int) -> bool:
    """*n* entries one subject apart, the n-th running an episode of at least the floor -- so the
    next statement cannot land on the pile."""
    bars: list[int] = [cell.entry_bar for cell in cells]
    return (len(cells) >= n
            and all(b - a == entry_bars for a, b in zip(bars[:n], bars[1:n]))
            and cells[n - 1].link_bars >= MIN_EPISODE_BARS)


def check_a_pile_of_three_is_three_entries_and_then_its_episode() -> None:
    """LS2.3: the first n - 1 cells abut and the n-th draws its link, in an area's last ground
    (`trade_cells`) and in a lead ground (`lead_cell`) alike. MUST REJECT the retired shape:
    duetto G/1's traced `pile=3` sounded FOUR abutting entries at bars 28-31."""
    built = trade_cells(start_bar=28, bars=10, entry_bars=1, links=_draw([3]),
                        rng=random.Random(0), pile=(3,), floor=MIN_EPISODE_BARS)
    assert _is_a_pile_of(n=3, cells=built, entry_bars=1), built
    lead = lead_cell(start_bar=28, room_max=4, waves=(3,), entry_bars=1, links=_draw([9]),
                     rng=random.Random(0), floor=MIN_EPISODE_BARS)
    assert lead == (TradeCell(28, 0), TradeCell(29, 0), TradeCell(30, 4))
    assert _is_a_pile_of(n=3, cells=lead, entry_bars=1)
    retired = (TradeCell(28, 0), TradeCell(29, 0), TradeCell(30, 0), TradeCell(31, 2))
    assert not _is_a_pile_of(n=3, cells=retired, entry_bars=1)


def check_a_ground_block_always_ends_on_an_episode() -> None:
    """The last cell absorbs the remainder, so the bar before the next arrival is a joint."""
    cells = trade_cells(start_bar=5, bars=12, entry_bars=1, links=_draw([2]),
                        rng=random.Random(0), pile=(), floor=MIN_EPISODE_BARS)
    last = cells[-1]
    assert last.entry_bar + 1 + last.link_bars == 17
    assert last.link_bars >= MIN_EPISODE_BARS


def check_a_draw_that_leaves_no_room_ends_the_block_with_the_remainder() -> None:
    """A 9-bar draw in a 12-bar block would leave 2 bars, under a cell: the draw ENDS the block and
    the cell's link is the remainder -- never a drawn link overwritten and never a redraw."""
    cells = trade_cells(start_bar=5, bars=12, entry_bars=1, links=_draw([9]),
                        rng=random.Random(0), pile=(), floor=MIN_EPISODE_BARS)
    assert cells == (TradeCell(entry_bar=5, link_bars=11),)


def check_a_three_bar_block_at_a_one_bar_subject_draws_no_link() -> None:
    """Its room admits one value -- the statement and a 2-bar episode -- so nothing is drawn and
    the link stream is left where it was (duetto G/1's `D.trade:3@25`). The 6-bar control shows
    the stream's state DOES move when a block has a choice to make."""
    rng = random.Random(0)
    before = rng.getstate()
    cells = trade_cells(start_bar=25, bars=3, entry_bars=1, links=_draw([5]), rng=rng,
                        pile=(), floor=MIN_EPISODE_BARS)
    assert cells == (TradeCell(entry_bar=25, link_bars=MIN_EPISODE_BARS),)
    assert rng.getstate() == before
    control = random.Random(0)
    trade_cells(start_bar=25, bars=6, entry_bars=1, links=_draw([5]), rng=control,
                pile=(), floor=MIN_EPISODE_BARS)
    assert control.getstate() != before


def check_a_lead_cell_whose_room_is_the_floor_draws_no_link() -> None:
    rng = random.Random(0)
    before = rng.getstate()
    cells = lead_cell(start_bar=3, room_max=MIN_EPISODE_BARS, waves=(1,), entry_bars=1,
                      links=_draw([7]), rng=rng, floor=MIN_EPISODE_BARS)
    assert cells == (TradeCell(entry_bar=3, link_bars=MIN_EPISODE_BARS),)
    assert rng.getstate() == before
    control = random.Random(0)
    lead_cell(start_bar=3, room_max=MIN_EPISODE_BARS + 1, waves=(1,), entry_bars=1,
              links=_draw([7]), rng=control, floor=MIN_EPISODE_BARS)
    assert control.getstate() != before


def check_a_lead_cell_without_room_for_its_floor_is_refused() -> None:
    """MUST REJECT: the fit check seats every lead cell's floor, so reaching here is a defect."""
    with pytest.raises(AssertionError, match="tiler defect"):
        lead_cell(start_bar=3, room_max=MIN_EPISODE_BARS - 1, waves=(1,), entry_bars=1,
                  links=_draw([7]), rng=random.Random(0), floor=MIN_EPISODE_BARS)


def check_a_block_that_cannot_hold_a_cell_is_refused() -> None:
    """MUST REJECT: never a shortened link."""
    with pytest.raises(AssertionError, match="a trade cell needs"):
        trade_cells(start_bar=5, bars=2, entry_bars=1, links=_draw([2]), rng=random.Random(0),
                    pile=(), floor=MIN_EPISODE_BARS)


def check_a_pile_that_exactly_fills_its_block_is_refused() -> None:
    """MUST REJECT: a pile of n entries fills n * entry_bars exactly, and must still leave the
    trailing episode -- never a trimmed pile, which would drop a certified combination."""
    with pytest.raises(AssertionError, match="far-point pile owes"):
        trade_cells(start_bar=5, bars=4, entry_bars=1, links=_draw([2]), rng=random.Random(0),
                    pile=(4,), floor=MIN_EPISODE_BARS)


def _block(
    *, start: int, bars: int, arrival: bool = True, station: str = "middle",
) -> DevelopmentBlock:
    return DevelopmentBlock(
        start_bar=start, bars=bars, device="D.trade",
        starts_on_arrival=arrival, station=station)


def check_only_the_far_points_ground_block_piles() -> None:
    assert pile_entries_for(block=_block(start=5, bars=9, station="middle"), pile_size=3) == 0
    assert pile_entries_for(
        block=_block(start=5, bars=9, station="far_point"), pile_size=3) == 3
    assert pile_entries_for(
        block=_block(start=5, bars=9, arrival=False, station="far_point"), pile_size=3) == 0


# ---------------------------------------------------------------------------
# The pile's size and the corpus populations
# ---------------------------------------------------------------------------


def _ledger_owing(*, piled: int) -> ExhibitionLedger:
    """A ledger owing *piled* mirror strettos at the far-point pile: a pile floor of piled + 1."""
    return ExhibitionLedger(combinations=tuple(
        Combination(kind="mirror_stretto", offset=Fraction(1, 2), interval=None,
                    station="far_point_pile", ordinal=i) for i in range(piled)))


def _pile_size(*, seat: SegmentLayout, piled: int) -> int:
    brief = dataclasses.replace(a_brief(), seed=1004, device_grammar=_SLICE)
    return pile_size_for(brief=brief, layouts=(seat,), far_point=seat.segment.start,
                         ledger=_ledger_owing(piled=piled), waves=(piled + 1,), entry_bars=1, minimum=_MINIMUM)


def check_the_pile_capacity_is_what_the_far_points_area_leaves() -> None:
    """Its bars, less its panels, less a `minimum` for every later ground, less the pile's own
    episode. A 9-bar area with a 4-bar panel seats exactly the owed 3; MUST REJECT an 8-bar one,
    and a 10-bar one whose second ground keeps its minimum -- the fit check seats the floor, so
    either is a tiler defect, never a trimmed pile."""
    panel: tuple[str, int] = ("D.sequence.up", 4)
    assert _pile_size(seat=SegmentLayout(range(28, 37), (("D.trade", 0), panel)), piled=2) == 3
    for seat in (SegmentLayout(range(28, 36), (("D.trade", 0), panel)),
                 SegmentLayout(range(28, 38), (("D.trade", 0), panel, ("D.trade", 0)))):
        with pytest.raises(AssertionError, match="tiler defect"):
            _pile_size(seat=seat, piled=2)


def check_a_ledger_owing_no_pile_places_none() -> None:
    seat = SegmentLayout(range(28, 38), (("D.trade", 0),))
    assert _pile_size(seat=seat, piled=0) == 0


def check_the_link_population_is_the_free_material_not_the_gap() -> None:
    """Every value is `(gap - subject) / subject`, strictly positive: the episode between two
    statements in subject lengths, never the onset-to-onset distance that encloses one of them."""
    populations = load_link_populations(slice_name=_SLICE)
    assert populations, "the slice yielded no link population"
    for work, values in populations.items():
        assert values, f"{work} was kept with an empty population"
        assert all(v > 0 for v in values), f"{work} carries a non-positive link"


def check_the_pile_sizes_exclude_the_exposition() -> None:
    """A chain of entries one subject-length apart is what an imitative EXPOSITION is, so the
    pooled series is mostly exposition; the development's own pile draws from the interior."""
    sizes = pile_sizes_interior(slice_name=_SLICE)
    assert sizes and min(sizes) >= 2, sizes


def check_the_drawn_pile_size_respects_the_ledgers_floor() -> None:
    """The ledger's requirement is a feasibility bound the corpus draw may exceed, never undercut."""
    assert draw_pile_size(slice_name=_SLICE, seed=1000, floor=4, ceiling=9) >= 4


def check_the_drawn_pile_size_is_held_to_the_areas_capacity() -> None:
    """#0505: the surplus above the ledger's floor is corpus flavour and fits the room it is
    given. Seeds 1004/1005 draw 3 and 4 against a floor of 2, and an area seating two takes two."""
    assert draw_pile_size(slice_name=_SLICE, seed=1004, floor=2, ceiling=9) == 3
    assert draw_pile_size(slice_name=_SLICE, seed=1005, floor=2, ceiling=9) == 4
    assert draw_pile_size(slice_name=_SLICE, seed=1004, floor=2, ceiling=2) == 2
    assert draw_pile_size(slice_name=_SLICE, seed=1005, floor=2, ceiling=2) == 2


def check_a_pile_ceiling_under_the_floor_is_refused() -> None:
    """The clamp may never drop a combination the exhibition owes: an empty range is the caller's
    defect (it must refuse the draw), not a pile silently trimmed below the floor."""
    with pytest.raises(AssertionError, match="ceiling"):
        draw_pile_size(slice_name=_SLICE, seed=1004, floor=3, ceiling=2)


# ---------------------------------------------------------------------------
# Stations
# ---------------------------------------------------------------------------


def check_the_far_point_is_the_greatest_fifths_distance() -> None:
    """Am sits three fifths from C and Dm one, so the tonal extreme of C-G-Am-Dm-C is Am --
    NOT the last excursion before the return, which is what a positional reading would pick."""
    journey = [(1, "C"), (9, "G"), (15, "Am"), (21, "Dm"), (27, "C")]
    assert far_point_bar(key_journey=journey, span=range(5, 30)) == 15
    assert tonic_return_bar(key_journey=journey) == 27
    assert station_of(start_bar=15, far_point=15, tonic_return=27) == "far_point"
    assert station_of(start_bar=21, far_point=15, tonic_return=27) == "middle"
    assert station_of(start_bar=27, far_point=15, tonic_return=27) == "return"


def check_a_tie_at_the_far_point_goes_to_the_later_arrival() -> None:
    """G and Dm both sit one fifth from C; the build rises, so the second visit is the peak."""
    journey = [(1, "C"), (9, "G"), (21, "Dm"), (27, "C")]
    assert far_point_bar(key_journey=journey, span=range(5, 30)) == 21


def check_a_journey_that_never_leaves_home_has_no_far_point() -> None:
    assert far_point_bar(key_journey=[(1, "C")], span=range(5, 30)) is None
    assert far_point_index(keys=["C"]) is None
    assert far_point_index(keys=["C", "Cm", "C"]) is None


def check_the_far_point_index_is_the_same_rule_over_bare_keys() -> None:
    """The reservation reads the far point before the arrivals have bars: the greatest fifths
    distance, ties to the LATER key, home by pitch class -- the three cases above, by index."""
    assert far_point_index(keys=["C", "G", "Am", "Dm", "C"]) == 2
    assert far_point_index(keys=["C", "G", "Dm", "C"]) == 2
    assert far_point_index(keys=["C", "G", "Cm"]) == 1


def check_home_is_the_tonic_pitch_class_not_the_key_string() -> None:
    """S0's rule, one rule for both layers: a parallel-mode area is still HOME. C-G-Cm returns on
    Cm (the key-string rule found no return and made Cm the far point, a distance of zero)."""
    journey = [(1, "C"), (9, "G"), (17, "Cm")]
    assert tonic_return_bar(key_journey=journey) == 17
    assert far_point_bar(key_journey=journey, span=range(1, 30)) == 9
    assert seam_station(key_journey=journey, arrival_bar=17) == "return"
    assert seam_station(key_journey=journey, arrival_bar=9) == "far_point"


def check_a_seam_station_tie_goes_to_the_later_arrival() -> None:
    """G and F both sit one fifth from C and neither is home: the later arrival is the far point
    and the earlier one the middle."""
    journey = [(1, "C"), (9, "G"), (17, "F")]
    assert seam_station(key_journey=journey, arrival_bar=17) == "far_point"
    assert seam_station(key_journey=journey, arrival_bar=9) == "middle"


def check_a_parallel_mode_first_arrival_is_the_exposition() -> None:
    """Cm has not left home (same tonic pitch class), so it stands before the first departure."""
    journey = [(1, "C"), (5, "Cm"), (9, "G"), (17, "C")]
    assert seam_station(key_journey=journey, arrival_bar=5) == "exposition"
    assert seam_station(key_journey=journey, arrival_bar=9) == "far_point"
    assert seam_station(key_journey=journey, arrival_bar=17) == "return"


def check_a_journey_that_ends_away_from_home_has_no_return_station() -> None:
    """Nothing after the last home area is the return: C-G-Am ends on Am, its far point (three
    fifths), and G is the middle -- `station_of`'s `>= tonic_return` reading would call both
    `return`, since the only home area is the first."""
    journey = [(1, "C"), (9, "G"), (17, "Am")]
    assert [seam_station(key_journey=journey, arrival_bar=b) for b in (9, 17)] == ["middle", "far_point"]


def check_every_seam_station_is_a_journey_station() -> None:
    journey = [(1, "C"), (5, "Cm"), (9, "G"), (13, "Am"), (17, "F#"), (21, "Dm"), (25, "C")]
    tokens = {seam_station(key_journey=journey, arrival_bar=b) for b, _key in journey[1:]}
    assert tokens <= set(JOURNEY_STATIONS)
    assert tokens == set(JOURNEY_STATIONS)


def check_a_seam_station_is_refused_off_an_arrival() -> None:
    """Must reject: the first bar and a bar inside an area are not seams."""
    journey = [(1, "C"), (9, "G"), (17, "C")]
    for bar in (1, 12):
        with pytest.raises(AssertionError, match="not an interior arrival"):
            seam_station(key_journey=journey, arrival_bar=bar)


def check_divisor_prefers_a_partition_that_can_hold_its_ordered_panels() -> None:
    segments = [range(1, 8), range(8, 16), range(16, 23)]
    caps = [1, 1, 1]
    devices = ("D.trade", "D.sequence.down", "D.sequence.down")
    assert apportion(segments=segments, caps=caps, panels=2) == [0, 1, 1]
    args = dict(segments=segments, caps=caps, panels=2, devices=devices,
                minimum=3, far_point=None, pile_opener=3)
    fit = fit_walk(**args, panel_bars=(0, 4, 5))
    assert fit is not None and fit[0] == [1, 1, 0]
    assert fit_walk(**args, panel_bars=(0, 5, 5)) is None
