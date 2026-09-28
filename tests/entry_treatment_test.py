"""The device an entry enters under, and the peroration's reserved slot.

Split from `formal_planner_test` (M008: that module is grandfathered over the cap and must not
grow). What it holds: the station table `treatment_for` reads off the exhibition ledger
(fingerprints W2), and the two assertions W1's journey reservation makes unreachable-by-
construction rather than fallbacks.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

import pytest

from common.domain import GeneratedSubjectPair
from planner import entry_planner
from planner.exhibition_ledger import build_ledger
from tests.genre_fixture import pile_entries_max
from tests.entry_plan_fixture import entry_args, planned
from tests.formal_planner_fixtures import make_pair


def check_treatment_table() -> None:
    """The device each caused entry enters under: the exhibition LEDGER by STATION, never a
    tension band (fingerprints W2).

    Falsifiable against the retired plateau, which gave the tightest device to every development
    entry above STRETTO_DEV_TENSION and another to the peroration -- so one combination could
    sound three times. Here each is placed once and a station with nothing owed is a statement."""
    pair = make_pair()
    ledger = build_ledger(pair=pair, schedule=None, stretto="required",
        pile_entries_max=pile_entries_max())
    # The exposition is always a plain statement, and exhibits nothing.
    assert entry_planner.treatment_for(
        span="exposition", cause="exposition", ledger=ledger, station=None,
        on_structural_arrival=False,
    ) == ("statement", None)
    # A development entry at NO station is a statement, however tense its bar.
    assert entry_planner.treatment_for(
        span="development", cause="trade", ledger=ledger, station=None,
        on_structural_arrival=False,
    ) == ("statement", None)
    # The first non-home arrival exhibits the inversion -- ONCE.
    treatment, combination = entry_planner.treatment_for(
        span="development", cause="arrival", ledger=ledger, station="first_arrival",
        on_structural_arrival=True,
    )
    assert treatment == "inversion" and combination is not None
    marked = ledger.mark(ordinal=combination.ordinal)
    assert entry_planner.treatment_for(
        span="development", cause="arrival", ledger=marked, station="first_arrival",
        on_structural_arrival=True,
    ) == ("statement", None), "the inversion was exhibited twice"
    # A pile entry takes the next pile combination, and NEVER on a structural arrival: a stretto
    # states the subject in both voices and has no independent bass to plant the arrival's root.
    assert entry_planner.treatment_for(
        span="development", cause="pile", ledger=ledger, station="far_point_pile",
        on_structural_arrival=True,
    ) == ("statement", None)
    # The peroration takes the best certified self offset.
    treatment, combination = entry_planner.treatment_for(
        span="peroration", cause="peroration", ledger=ledger, station="peroration",
        on_structural_arrival=False,
    )
    assert treatment == "stretto" and combination is not None
    assert combination.offset == pair.stretto_offset
    # A pair that certifies nothing yields an empty ledger: every entry is a statement.
    no_devices = build_ledger(
        pair=dataclasses.replace(pair, stretto_offset=None, stretto_offsets=()),
        schedule=None, stretto="none", pile_entries_max=pile_entries_max())
    assert no_devices.combinations == () or all(
        c.kind != "stretto" for c in no_devices.combinations)
    assert entry_planner.treatment_for(
        span="peroration", cause="peroration", ledger=no_devices, station="peroration",
        on_structural_arrival=False,
    ) == ("statement", None)


def check_the_peroration_refuses_a_structural_arrival() -> None:
    """W1's journey reservation puts the recap at least one subject after the tonic return, so
    the peroration can never land on an arrival. The assertion says so; nothing branches on it."""
    ledger = build_ledger(pair=make_pair(), schedule=None, stretto="required",
        pile_entries_max=pile_entries_max())
    with pytest.raises(AssertionError, match="structural arrival"):
        entry_planner.treatment_for(
            span="peroration", cause="peroration", ledger=ledger, station="peroration",
            on_structural_arrival=True,
        )


def check_peroration_reserves_a_pre_cadential_bar() -> None:
    """#0035: a terminal PAC always keeps at least one episode bar before it for the dominant
    preparation -- the peroration never lands flush against the close.

    On a well-formed plan the recap slot is free and the entry ends two bars before the cadence
    resolves; that is what W1's journey reservation guarantees for every imitative plan."""
    args = entry_args()
    entries = planned(args)
    total_bars: int = args["total_bars"]
    prep_bar: int = total_bars - 2  # where _apply_dominant_prep starts
    owned: set[int] = set()
    for e in entries:
        owned.update(range(e.bar, e.bar + e.entry_bars))
    assert prep_bar not in owned, (
        f"bar {prep_bar} (the terminal PAC's prep bar) is entry-owned: "
        f"{sorted(owned)} -- the peroration was placed flush (#0035)"
    )
    assert any(e.cause == "peroration" for e in entries), "no peroration was placed"
    assert planned(args) == entries, "non-deterministic"


def check_a_blocked_recap_refuses_rather_than_sliding() -> None:
    """MUST REJECT (fingerprints W2 S4.4): the retired one-bar-prep FALLBACK.

    A cadence on the recap slot used to slide the peroration a bar later, or drop it; either way
    the exhibition would then owe an unplaced stretto and `device_attest` would refuse the piece.
    W1's journey reservation makes the slot free on every imitative plan, so the branch is
    unreachable by construction and the assertion is what says so."""
    with pytest.raises(AssertionError, match="recap slot"):
        planned(entry_args(block_the_recap=True))


