"""The development's layout and its corpus draws (fingerprints W1).

The segment layout, the trade cells and the link/pile populations, with the fixtures each MUST
reject. Nothing here is extracted from a composed piece (E008); the corpus numbers are read from
the committed `entry_spacing.yaml` through the loaders, which is what the engine reads.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import DevelopmentBlock
from common.constants import MIN_EPISODE_BARS
from planner.development_cells import draw_pile_size, pile_entries_for, trade_cells
from planner.development_links import (
    LinkDraw,
    load_link_populations,
    next_link,
    pile_sizes_interior,
)
from planner.development_stations import far_point_bar, station_of, tonic_return_bar
from planner.development_walk import pile_seats
from planner.development_tiler import lay_out, segments_of
from tests.genre_fixture import form_field

_SLICE: str = form_field(form="imitative", field="device_grammar")
_SPANS: dict[str, int] = {
    "D.trade": 20, "D.sequence.up": 3, "D.sequence.down": 3, "D.modulate": 3,
    "D.pedal": 4, "D.solo": 1, "D.imitate": 1,
}


def _bars_of(device: str) -> int:
    return _SPANS[device]


# ---------------------------------------------------------------------------
# Segments and layout
# ---------------------------------------------------------------------------


def check_segments_cut_at_every_arrival() -> None:
    assert segments_of(first_bar=3, last_bar=20, boundaries=frozenset({9, 15})) == [
        range(3, 9), range(9, 15), range(15, 21)]


def check_a_segment_stops_at_an_interior_cadence_and_resumes_after_it() -> None:
    """A cadence owns its own bars; the blocks tile what is left."""
    assert segments_of(
        first_bar=3, last_bar=14, boundaries=frozenset(),
        cadence_bars=frozenset({8, 9})) == [range(3, 8), range(10, 15)]


def check_the_ground_takes_the_residual_and_the_panel_its_mined_span() -> None:
    """W1's brief in its own words: the walk sizes the PANELS, the ground is what is left. The
    prelude's proportional tiler stretched a lone panel across its whole segment instead."""
    laid = lay_out(
        segments=[range(3, 23)], devices=("D.trade", "D.sequence.up"),
        bars_of=_bars_of, minimum=3)
    assert laid == ((3, 17, "D.trade"), (20, 3, "D.sequence.up"))


def check_every_segment_opens_on_its_ground() -> None:
    """So a key arrival is stated by a trade cell and the panel after it departs from that
    statement."""
    laid = lay_out(
        segments=[range(3, 13), range(13, 23)],
        devices=("D.trade", "D.sequence.up", "D.modulate"), bars_of=_bars_of, minimum=3)
    assert laid is not None
    assert [device for _start, _bars, device in laid][0] == "D.trade"
    assert [start for start, _bars, _device in laid][0] == 3
    assert any(start == 13 and device == "D.trade" for start, _bars, device in laid)


def check_a_segment_too_short_for_one_block_is_rejected() -> None:
    """A rejected DRAW, not a fault: the caller walks again, then refuses naming the span."""
    assert lay_out(
        segments=[range(3, 5)], devices=("D.trade",), bars_of=_bars_of, minimum=4) is None


def check_more_panels_than_the_segments_can_hold_is_rejected() -> None:
    assert lay_out(
        segments=[range(3, 9)], devices=("D.trade", "D.sequence.up", "D.modulate", "D.pedal"),
        bars_of=_bars_of, minimum=4) is None


def check_the_layout_covers_the_segments_exactly() -> None:
    laid = lay_out(
        segments=[range(3, 15), range(15, 25)],
        devices=("D.trade", "D.sequence.down", "D.modulate"), bars_of=_bars_of, minimum=3)
    assert laid is not None
    assert sum(bars for _start, bars, _device in laid) == 22
    for (start, bars, _d), (next_start, _b, _e) in zip(laid, laid[1:]):
        assert start + bars == next_start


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


# ---------------------------------------------------------------------------
# Trade cells and the pile
# ---------------------------------------------------------------------------


def _draw(values: list[Fraction]) -> LinkDraw:
    return LinkDraw(members=("fixture",), weights=(1.0,), populations=(tuple(values),))


def _block(*, start: int, bars: int, arrival: bool = True, station: str = "middle"):
    return DevelopmentBlock(
        start_bar=start, bars=bars, device="D.trade",
        starts_on_arrival=arrival, station=station)


def check_a_ground_block_always_ends_on_an_episode() -> None:
    """The last cell absorbs the remainder, so the bar before the next arrival is a joint."""
    import random
    cells = trade_cells(
        block=_block(start=5, bars=12), entry_bars=1, links=_draw([Fraction(2)]),
        rng=random.Random(0), pile_entries=0, floor=MIN_EPISODE_BARS)
    last = cells[-1]
    assert last.entry_bar + 1 + last.link_bars == 17
    assert last.link_bars >= MIN_EPISODE_BARS


def check_the_pile_abuts_its_entries() -> None:
    import random
    cells = trade_cells(
        block=_block(start=5, bars=9, station="far_point"), entry_bars=1,
        links=_draw([Fraction(2)]), rng=random.Random(0), pile_entries=3,
        floor=MIN_EPISODE_BARS)
    assert [c.link_bars for c in cells[:2]] == [0, 0]


def check_a_block_that_cannot_hold_a_cell_is_refused() -> None:
    """MUST REJECT: never a shortened link."""
    import random
    with pytest.raises(AssertionError, match="a trade cell needs"):
        trade_cells(
            block=_block(start=5, bars=2), entry_bars=1, links=_draw([Fraction(2)]),
            rng=random.Random(0), pile_entries=0, floor=MIN_EPISODE_BARS)


def check_a_pile_that_exactly_fills_its_block_is_refused() -> None:
    """MUST REJECT: a pile of n entries fills n * entry_bars exactly, and must still leave the
    trailing episode -- never a trimmed pile, which would drop a certified combination."""
    import random
    with pytest.raises(AssertionError, match="far-point pile owes"):
        trade_cells(
            block=_block(start=5, bars=4, station="far_point"), entry_bars=1,
            links=_draw([Fraction(2)]), rng=random.Random(0), pile_entries=4,
            floor=MIN_EPISODE_BARS)


def check_only_the_far_points_ground_block_piles() -> None:
    assert pile_entries_for(block=_block(start=5, bars=9, station="middle"), pile_size=3) == 0
    assert pile_entries_for(
        block=_block(start=5, bars=9, station="far_point"), pile_size=3) == 3
    assert pile_entries_for(
        block=_block(start=5, bars=9, arrival=False, station="far_point"), pile_size=3) == 0


# ---------------------------------------------------------------------------
# The corpus populations
# ---------------------------------------------------------------------------


def check_the_link_population_is_the_free_material_not_the_gap() -> None:
    """Every value is `gap - subject`, strictly positive: the episode between two statements,
    never the onset-to-onset distance that encloses one of them."""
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


def check_a_drawn_link_is_never_below_the_renderable_floor() -> None:
    import random
    draw = _draw([Fraction(1, 3), Fraction(19)])
    rng = random.Random(7)
    assert all(
        next_link(draw=draw, rng=rng, floor=MIN_EPISODE_BARS) >= MIN_EPISODE_BARS
        for _ in range(40))


def check_the_drawn_pile_size_respects_the_ledgers_floor() -> None:
    """The ledger's requirement is a feasibility bound the corpus draw may exceed, never undercut."""
    assert draw_pile_size(slice_name=_SLICE, seed=1000, floor=4, ceiling=9) >= 4


def check_the_drawn_pile_size_is_held_to_the_blocks_capacity() -> None:
    """#0505: the surplus above the ledger's floor is corpus flavour and fits the room it is
    given. Seeds 1004/1005 draw 3 and 4 against a floor of 2 -- the two shapes that refused ten
    duetto seeds -- and a block seating two must take two."""
    assert draw_pile_size(slice_name=_SLICE, seed=1004, floor=2, ceiling=9) == 3
    assert draw_pile_size(slice_name=_SLICE, seed=1005, floor=2, ceiling=9) == 4
    assert draw_pile_size(slice_name=_SLICE, seed=1004, floor=2, ceiling=2) == 2
    assert draw_pile_size(slice_name=_SLICE, seed=1005, floor=2, ceiling=2) == 2


def check_a_pile_ceiling_under_the_floor_is_refused() -> None:
    """The clamp may never drop a combination the exhibition owes: an empty range is the caller's
    defect (it must refuse the block), not a pile silently trimmed below the floor."""
    with pytest.raises(AssertionError, match="ceiling"):
        draw_pile_size(slice_name=_SLICE, seed=1004, floor=3, ceiling=2)


def check_the_far_point_must_seat_the_pile_the_ledger_owes() -> None:
    """The fourth condition on the conditioned walk. The ten refusing duetto seeds all owed two
    entries of one bar, needing 2 + MIN_EPISODE_BARS; a three-bar far-point block is the shape
    that could not seat them, and a ground block one bar longer can."""
    needs: int = 2 * 1 + MIN_EPISODE_BARS
    short = ((3, 3, "D.sequence.up"), (29, 3, "D.trade"), (32, 3, "D.sequence.down"))
    assert not pile_seats(blocks=short, far_point=29, needs_bars=needs)
    long = ((3, 3, "D.sequence.up"), (29, 4, "D.trade"), (33, 3, "D.sequence.down"))
    assert pile_seats(blocks=long, far_point=29, needs_bars=needs)


def check_a_panel_on_the_far_point_cannot_seat_the_pile() -> None:
    """Only a GROUND block carries entries, however long the panel that opens the far point is."""
    panel = ((3, 3, "D.trade"), (29, 9, "D.sequence.down"))
    assert not pile_seats(blocks=panel, far_point=29, needs_bars=2 * 1 + MIN_EPISODE_BARS)
