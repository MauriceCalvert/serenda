"""The weave's record of the strettos its search DEPLOYED (WS, docs/Tier3_Design/nvoice_parts.md
S10.6 item 150): ``weave_deployed.DeployedStretto`` / ``WovenBody`` and
``weaver_search_steps.recorded``, the step that writes the record where ``_try`` accepts a candidate.

A stretto coordinate carries its parts, a ``weaver_station.StrettoCoord("stretto", level, delay,
lead, follower)`` (``weaver_station.stretto_candidates``), so the record takes its lead, follower and
delay from the coordinate by name and its bar from the station's entry, ``entries[next_k - 1]``, and
is PREPENDED (the deeper strettos were recorded first, on the way back), keeping bar order.

REJECT halves (E007): a record with bar 0, a stretto answering in its own part, a zero delay, a
negative part, and a body whose strettos are out of bar order are refused; a statement, march,
inversion or exposition coordinate records no stretto, an ``Unplaceable`` passes through ``recorded`` unchanged; and a
stretto coordinate at an entry the plan does not treat as a stretto is refused.
"""
from fractions import Fraction

import pytest

from common.domain import EntrySpec
from common.domain_realisation_entry import EntryRealisation
from weave.weave_deployed import DeployedStretto, WovenBody
from weave.weave_note import Placed
from weave.weaver_search_steps import Unplaceable, recorded
from weave.weaver_station import StrettoCoord
from weave.weave_complex import example_a

_DELAY: Fraction = Fraction(3, 8)
_COORD: StrettoCoord = StrettoCoord(kind="stretto", level=1, delay=_DELAY, lead=2, follower=0)
_SURFACE: list[Placed] = [Placed(pitch=69, onset=Fraction(0), duration=Fraction(1, 4), voice=0,
                                 degree=1, role="S", prov="fixture")]
_LATER: DeployedStretto = DeployedStretto(bar=9, lead=2, follower=0, delay=Fraction(1, 4))


def _entry(bar: int, treatment: str) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=1, treatment=treatment, register={},
                     delay=None, entry_bars=1, octaves={})


# The station under test is the bar-5 entry, entries[1]: `_try` reaches it with next_k 2.
_ENTRIES: list[EntrySpec] = [_entry(1, "statement"), _entry(5, "stretto"), _entry(9, "stretto")]
_NEXT_K: int = 2

# `recorded` also writes the accepted block's realisation rows (weave_record): an empty block on an example complex
# adds only an empty spelling row, so these tests read the stretto and march records exactly as before.
_REC: dict = {"block": [], "heard": [], "cx": example_a(), "grid": None, "stamps": ()}


def _row(s: DeployedStretto) -> EntryRealisation:
    """The entry row a deployed stretto is read from (``WovenBody.strettos``)."""
    return EntryRealisation(bar=s.bar, planned_treatment="stretto", kind="stretto", lead=s.lead, follower=s.follower,
                            level=0, want=0, axis=None, delay=s.delay, kept=None, lines=(), deviations=())


def _body() -> WovenBody:
    """A deeper assembly's result: the surface, with the later bar-9 stretto already recorded."""
    return WovenBody(surface=_SURFACE, entries=(_row(_LATER),))


# --- DeployedStretto / WovenBody -----------------------------------------------------------

def check_a_deployed_stretto_holds_its_entry_parts_and_delay() -> None:
    s = DeployedStretto(bar=5, lead=2, follower=0, delay=_DELAY)
    assert (s.bar, s.lead, s.follower, s.delay) == (5, 2, 0, _DELAY)


def check_a_deployed_stretto_at_bar_zero_is_rejected() -> None:
    with pytest.raises(AssertionError, match="1-based"):
        DeployedStretto(bar=0, lead=2, follower=0, delay=_DELAY)


def check_a_stretto_answering_in_its_own_part_is_rejected() -> None:
    with pytest.raises(AssertionError, match="ANOTHER part"):
        DeployedStretto(bar=5, lead=1, follower=1, delay=_DELAY)


def check_a_stretto_with_no_delay_is_rejected() -> None:
    with pytest.raises(AssertionError, match="delay must be > 0"):
        DeployedStretto(bar=5, lead=2, follower=0, delay=Fraction(0))


def check_a_stretto_on_a_negative_part_is_rejected() -> None:
    with pytest.raises(AssertionError, match="indices >= 0"):
        DeployedStretto(bar=5, lead=-1, follower=0, delay=_DELAY)


def check_a_body_whose_strettos_are_out_of_bar_order_is_rejected() -> None:
    first = DeployedStretto(bar=5, lead=2, follower=0, delay=_DELAY)
    assert WovenBody(surface=_SURFACE, entries=(_row(first), _row(_LATER))).strettos == (first, _LATER)
    with pytest.raises(AssertionError, match="in bar order"):
        WovenBody(surface=_SURFACE, entries=(_row(_LATER), _row(first)))
    with pytest.raises(AssertionError, match="one per entry"):
        WovenBody(surface=_SURFACE, entries=(_row(first), _row(first)))


# --- recorded ---------------------------------------------------------------------------

def check_a_stretto_coord_compares_and_hashes_as_its_plain_tuple() -> None:
    """The novelty set's membership is unchanged by the named coordinate: it is equal to, and hashes
    as, the plain ``("stretto", level, delay, lead, follower)`` tuple it replaced."""
    plain: tuple = ("stretto", 1, _DELAY, 2, 0)
    assert _COORD == plain and hash(_COORD) == hash(plain)
    assert plain in frozenset({_COORD}) and _COORD in frozenset({plain})


def check_a_stretto_coordinate_prepends_its_record() -> None:
    """The record's bar is the station's entry (``entries[next_k - 1]``), its lead, follower and
    delay the coordinate's; it goes in FRONT of the deeper record, and the surface is untouched."""
    got = recorded(_body(), _COORD, entries=_ENTRIES, next_k=_NEXT_K, **_REC)
    assert isinstance(got, WovenBody), got
    assert got.strettos == (DeployedStretto(bar=_ENTRIES[_NEXT_K - 1].bar, lead=2, follower=0,
                                            delay=_DELAY), _LATER), got.strettos
    assert got.strettos[0].bar == 5
    assert got.surface is _SURFACE


@pytest.mark.parametrize("coord", [
    ("stmt", 0, (1, 0, 2), (), ()),
    ("inv", 0, 3, (1, 0, 2), ()),
    ("exp", 1, ()),
])
def check_a_coordinate_that_is_not_a_stretto_records_no_stretto(coord: tuple) -> None:
    """It adds its block's realisation rows (weave_record) and no stretto; the surface is untouched."""
    done = _body()
    got = recorded(done, coord, entries=_ENTRIES, next_k=_NEXT_K, **_REC)
    assert isinstance(got, WovenBody) and got.strettos == done.strettos and got.surface is _SURFACE
    assert len(got.spellings) == 1


def check_a_march_is_recorded_as_planned_or_parity() -> None:
    """A march goes in FRONT of the deeper record: True where it took the plan's copy levels (its coordinate carries the
    level tuple), False for the parity march (a direction); strettos and surface untouched."""
    parity = recorded(_body(), ("march", "m0", "m1", -1), entries=_ENTRIES, next_k=_NEXT_K, **_REC)
    planned = recorded(parity, ("march", "m0", "m1", (0, 3, -1, 2)), entries=_ENTRIES, next_k=_NEXT_K, **_REC)
    assert parity.marches == (False,) and planned.marches == (True, False)
    assert planned.strettos == _body().strettos and planned.surface is _SURFACE


def check_an_unplaceable_passes_through_unchanged() -> None:
    done = Unplaceable(station="the station")
    assert recorded(done, _COORD, entries=_ENTRIES, next_k=_NEXT_K, **_REC) is done


def check_a_stretto_coordinate_at_an_entry_not_planned_as_a_stretto_is_rejected() -> None:
    """Only a planned stretto station draws a stretto candidate: a stretto coordinate reaching the
    bar-1 statement means ``next_k`` does not name the stretto's entry."""
    with pytest.raises(AssertionError, match="'statement'"):
        recorded(_body(), _COORD, entries=_ENTRIES, next_k=1, **_REC)
