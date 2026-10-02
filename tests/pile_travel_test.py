"""The far-point pile CAPPED at Bach's size, its surplus strettos TRAVELLING (operator ruling
2026-09-28, cap and spread).

Blind Bob refused duetto D/37 for a pile of seven same-key statements -- "twelve bars go nowhere"
-- and the operator agreed. The pile now holds at most the largest interior pile of the genre's
device slice, arrival included, and every further stretto is still exhibited once, on a
development entry in ANOTHER key. These pin the cap, the host rule and the three places that
honour the new station, each with the input it must refuse.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

import pytest

from common.domain import (
    TRAVEL_STATION,
    DevelopmentBlock,
    DevelopmentPlan,
    DeviceSchedule,
    EntryCause,
)
from common.testing.dto_builders import a_entry_spec, a_pair
from planner.development_cells import TradeCell, draw_pile_size
from planner.development_travel import travel_hosts
from planner.entry_planner_treatment import treatment_for
from planner.exhibition_ledger import build_ledger
from planner.plan_invariants_exhibition import _station_honoured
from tests.genre_fixture import form_field, pile_entries_max


def _rich():
    """prize_C_42_09's certification: four self strettos (the best, 5/16, closes the piece) and
    three mirror strettos -- six owed at the far point against a cap of three."""
    return dataclasses.replace(
        a_pair(), stretto_offset=None,
        stretto_offsets=(
            (Fraction(5, 16), 0.69, 1.0), (Fraction(3, 8), 0.62, 1.0),
            (Fraction(7, 16), 0.56, 1.0), (Fraction(1, 2), 0.5, 1.0)),
        inversion_stretto_offsets=(
            (Fraction(1, 4), 0.75, 0.82), (Fraction(7, 16), 0.56, 0.83),
            (Fraction(1, 2), 0.5, 0.82)))


def _ledger(pair=None, cap: int | None = None):
    return build_ledger(
        pair=_rich() if pair is None else pair,
        schedule=DeviceSchedule(deploy_mirror_stretto=True), stretto="required",
        pile_entries_max=pile_entries_max() if cap is None else cap)


# ---------------------------------------------------------------------------
# The cap
# ---------------------------------------------------------------------------


def check_the_pile_holds_bachs_size_and_the_rest_travel() -> None:
    """The corpus cap is 4 entries: the arrival and the first three far-point combinations in
    build order -- the mirrors -- stay; the further self strettos travel; the best self offset whose
    overhang lands on a beat closes the piece (ruling 2026-10-02: the best, 5/16, would hand the
    preparation an off-beat overhang, so 1/2 closes and 5/16 travels). Ordinals and build order are
    untouched."""
    ledger = _ledger()
    assert pile_entries_max() == 4
    assert ledger.pile_floor() == 4
    assert [c.offset for c in ledger.combinations if c.station == "far_point_pile"] == [
        Fraction(7, 16), Fraction(1, 4), Fraction(1, 2)]
    assert [c.offset for c in ledger.travelling()] == [
        Fraction(5, 16), Fraction(3, 8), Fraction(7, 16)]
    assert ledger.next_for(station="peroration").offset == Fraction(1, 2)
    assert [c.ordinal for c in ledger.combinations] == list(range(len(ledger.combinations)))


def check_a_pile_within_the_cap_travels_nothing() -> None:
    """Nearly every subject: nothing moves, so the piece is what it was."""
    modest = dataclasses.replace(
        a_pair(), stretto_offset=None,
        stretto_offsets=((Fraction(1, 4), 0.60, 0.70), (Fraction(3, 16), 0.81, 0.91)))
    assert _ledger(pair=modest).travelling() == ()


def check_a_cap_under_two_is_refused() -> None:
    """MUST REJECT: a pile is its arrival and at least one stretto."""
    with pytest.raises(AssertionError, match="cannot be under 2"):
        _ledger(cap=1)


# ---------------------------------------------------------------------------
# The hosts
# ---------------------------------------------------------------------------

# A development from bar 3 with arrivals at 8, 17 (the far point), 26 and 37 (the return). Hosts on
# offer: home 3 (ground); the first-arrival area 11 (ground) and 13 (panel); the far point's own
# 22 (ground, after a pile of three -- never a host); 29 (ground) and 33 (panel); the return 40
# (panel). The arrivals 8, 17, 26 and 37 and the pile 17-19 never host.
_BLOCKS: tuple[tuple[int, int, str], ...] = (
    (3, 5, "D.trade"), (8, 5, "D.trade"), (13, 4, "D.sequence.down"), (17, 9, "D.trade"),
    (26, 7, "D.trade"), (33, 4, "D.sequence.up"), (37, 3, "D.trade"), (40, 3, "D.modulate"))
_CELLS: tuple[tuple[TradeCell, ...], ...] = (
    (TradeCell(3, 4),), (TradeCell(8, 2), TradeCell(11, 1)), (TradeCell(13, 3),),
    (TradeCell(17, 0), TradeCell(18, 0), TradeCell(19, 2), TradeCell(22, 3)),
    (TradeCell(26, 2), TradeCell(29, 3)), (TradeCell(33, 3),), (TradeCell(37, 2),),
    (TradeCell(40, 2),))


def _hosts(wanted: int) -> tuple[int, ...]:
    return travel_hosts(blocks=_BLOCKS, cells=_CELLS, arrivals=(8, 17, 26, 37), far_point=17,
                        pile_size=3, wanted=wanted)


def check_hosts_visit_the_middle_keys_then_the_return_then_home() -> None:
    """One per key area per pass: the middle areas first, a ground cell before a panel's
    departure; then the return; then home; then a second pass."""
    assert _hosts(0) == ()
    assert _hosts(2) == (11, 29)
    assert _hosts(3) == (11, 29, 40)
    assert _hosts(5) == (3, 11, 13, 29, 40)


def check_a_host_is_never_an_arrival_the_pile_or_the_far_points_key() -> None:
    """MUST REJECT every such cell: asking for more hosts than there are returns only the six
    legal ones, which the draw refuses as a walk."""
    offered = _hosts(8)
    assert offered == (3, 11, 13, 29, 33, 40)
    assert not set(offered) & {8, 17, 18, 19, 22, 26, 37}


# ---------------------------------------------------------------------------
# The three places that honour the station
# ---------------------------------------------------------------------------


def check_a_travel_host_takes_the_next_travelling_stretto() -> None:
    """In build order; MUST REJECT a travel host on a structural arrival."""
    treatment, combination = treatment_for(
        span="development", cause="trade", ledger=_ledger(), station=TRAVEL_STATION,
        on_structural_arrival=False)
    assert (treatment, combination.offset) == ("stretto", Fraction(5, 16))
    with pytest.raises(AssertionError, match="structural arrival"):
        treatment_for(span="development", cause="trade", ledger=_ledger(),
                      station=TRAVEL_STATION, on_structural_arrival=True)


def check_a_travelling_stretto_off_its_hosts_is_refused() -> None:
    """MUST REJECT a travelling combination on a pile cell or an arrival; accept it on a trade."""
    ledger = _ledger()
    travel: int = ledger.travelling()[0].ordinal
    for cause in ("pile", "arrival"):
        entry = dataclasses.replace(a_entry_spec(bar=22), combination=travel, cause=cause)
        with pytest.raises(ValueError, match="travels to"):
            _station_honoured(ledger=ledger, entries=[entry])
    _station_honoured(ledger=ledger, entries=[
        dataclasses.replace(a_entry_spec(bar=29), combination=travel, cause="trade")])


def check_a_plan_hosting_travel_on_an_arrival_is_refused() -> None:
    """MUST REJECT: the plan's travel bars may name only trade, panel-start or panel-end causes."""
    blocks = (DevelopmentBlock(start_bar=8, bars=5, device="D.trade", starts_on_arrival=True,
                               station="middle"),)
    causes = (EntryCause(bar=8, cause="arrival", block_index=0),
              EntryCause(bar=11, cause="trade", block_index=0))
    plan = DevelopmentPlan(blocks=blocks, causes=causes, link_members=(), link_weights=(),
                           travel_bars=(11,))
    assert plan.station_for(causes[1]) == TRAVEL_STATION
    with pytest.raises(AssertionError, match="cannot host a stretto"):
        DevelopmentPlan(blocks=blocks, causes=causes, link_members=(), link_weights=(),
                        travel_bars=(8,))


def check_a_pile_floor_above_the_corpus_cap_is_refused() -> None:
    """MUST REJECT: the ledger caps its pile at the slice's largest interior pile, so a floor above
    it means the ledger was built against another cap."""
    slice_name: str = form_field(form="imitative", field="device_grammar")
    assert draw_pile_size(slice_name=slice_name, seed=1004, floor=pile_entries_max(),
                          ceiling=pile_entries_max()) == pile_entries_max()
    with pytest.raises(AssertionError, match="largest interior pile"):
        draw_pile_size(slice_name=slice_name, seed=1004, floor=pile_entries_max() + 1,
                       ceiling=pile_entries_max() + 2)
