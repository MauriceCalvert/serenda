"""Tests for the YIELD hand-off on keyboard_3 (stage KB3.3, `planner.texture_yield`; his ruling (a), 2026-10-02 night).

On keyboard_3 (`principal_of`: upper->lower, middle->lower, lower->upper) the outgoing part of a hand-over sits as the
incoming first span's SECONDARY on three pairs and as its PRINCIPAL on the other three. The texture plan holds it in
the first bar wherever the texture can: every secondary, and a principal whose family can hold one note. The rest are
unmarked and counted. Every property ships with the case it must REJECT.
"""
import dataclasses

import pytest

from common.domain import FigurationSpec
from common.domain_owner_schedule import of_bars
from common.domain_seat_targets import SeatTargets
from common.formation_load import load_formation
from common.testing.dto_builders import a_figuration_spec, a_instrument, a_scoring
from planner.texture_plan import plan_texture
from planner.texture_secondary import SecondaryDraw
from planner.texture_yield import held_handoffs, mark_yield, seat_yield

_U, _M, _L = 0, 1, 2
_SPIN: str = "swap_turn"
_DIALOGUE: str = "spun_dialogue"
_LEAPBASS: str = "spun_leapbass"
_HOMES: SeatTargets = SeatTargets(name="frame_homes", by_part=(72, 65, 52), principal_lift=0)


def _three():
    return dataclasses.replace(a_scoring(assignments={v: a_instrument(name=f"v{v}") for v in (0, 1, 2)}),
                               formation=load_formation("keyboard_3"))


def _plan(leads: list[int], families: list[str]) -> tuple[list[FigurationSpec], object]:
    """One 2-bar span per lead, in order, each its own turn; planned, then held and marked."""
    spans = [dataclasses.replace(a_figuration_spec(start_bar=1 + 2 * i, bars=2, lead_part=lead), figure_family=family)
             for i, (lead, family) in enumerate(zip(leads, families))]
    owners = of_bars(first_bar=1, owners=[lead for lead in leads for _ in range(2)], causes=[_SPIN] * 2 * len(leads))
    planned = plan_texture(figurations=spans, owners=owners, scoring=_three(), base_subdivision=4, seat_targets=_HOMES,
                           secondaries=SecondaryDraw(seed=3, devices={s.start_bar: "none" for s in spans}))
    held = seat_yield(figurations=planned, owners=owners)
    return held, mark_yield(owners=owners, figurations=held)


def _seat(spans: list[FigurationSpec], start: int, part: int):
    span = next(s for s in spans if s.start_bar == start)
    return next(s for s in span.texture.seats if s.part == part)


def check_the_outgoing_secondary_is_held_on_the_three_secondary_pairs() -> None:
    """upper->middle, middle->lower: the outgoing part is the incoming span's secondary; it keeps its DRAWN role for
    the span and takes the first-bar hold (the hold is one bar's); the turn is marked yield."""
    spans, owners = _plan([_U, _M, _L, _M], [_DIALOGUE] * 4)
    for start, outgoing in ((3, _U), (5, _M)):
        seat = _seat(spans, start, outgoing)
        assert (seat.klass, seat.first_bar_hold) == ("secondary", True) and (seat.role, seat.material) in {
            ("C", "line"), ("H", "held")}, seat
    assert all("yield" in t.mark for t in owners.turns[1:]), owners.turns
    assert held_handoffs(owners=owners, figurations=spans) == ()


def check_the_outgoing_principal_is_held_where_its_family_can_hold() -> None:
    """lower->upper and upper->lower leave the outgoing part as the incoming's principal: a dialogue peer holds its
    first bar (the seat keeps its role and material), and the turn is marked."""
    spans, owners = _plan([_L, _U, _L], [_DIALOGUE] * 3)
    for start, outgoing in ((3, _L), (5, _U)):
        seat = _seat(spans, start, outgoing)
        assert (seat.klass, seat.material, seat.first_bar_hold) == ("principal", "peer", True), seat
    assert held_handoffs(owners=owners, figurations=spans) == ()


def check_a_principal_that_cannot_hold_is_left_unmarked_and_counted() -> None:
    """A leaping bass cannot hold one note: the hand-over upper->lower onto it is planned unmarked, and the check
    returns it for the census -- never refused, never marked."""
    spans, owners = _plan([_U, _L], [_DIALOGUE, _LEAPBASS])
    assert not _seat(spans, 3, _U).first_bar_hold and "yield" not in owners.turns[1].mark
    assert held_handoffs(owners=owners, figurations=spans) == (3,)


def check_a_holdable_hand_off_missing_its_seat_fact_is_refused() -> None:
    """REJECT: a plan whose holdable hand-off was not held (seat_yield skipped) fails the hard check by name."""
    spans = [dataclasses.replace(a_figuration_spec(start_bar=1 + 2 * i, bars=2, lead_part=lead), figure_family=_DIALOGUE)
             for i, lead in enumerate((_U, _M))]
    owners = of_bars(first_bar=1, owners=[_U, _U, _M, _M], causes=[_SPIN] * 4)
    planned = plan_texture(figurations=spans, owners=owners, scoring=_three(), base_subdivision=4, seat_targets=_HOMES,
                           secondaries=SecondaryDraw(seed=3, devices={1: "none", 3: "none"}))
    with pytest.raises(AssertionError, match="holdable True, held False, marked False"):
        held_handoffs(owners=owners, figurations=planned)


def check_a_hand_off_into_a_solo_turn_is_left_unmarked() -> None:
    """A solo turn seats every non-runner T: the outgoing part RESTS, so it is not held -- the hand-off is counted
    unmarked, never a crash (the critique's MAJOR 1)."""
    spans = [dataclasses.replace(a_figuration_spec(start_bar=1 + 2 * i, bars=2, lead_part=lead), figure_family=_DIALOGUE)
             for i, lead in enumerate((_U, _M))]
    owners = of_bars(first_bar=1, owners=[_U, _U, _M, _M], causes=[_SPIN, _SPIN, "solo", "solo"])
    planned = plan_texture(figurations=spans, owners=owners, scoring=_three(), base_subdivision=4, seat_targets=_HOMES,
                           secondaries=SecondaryDraw(seed=3, devices={1: "none", 3: "none"}))
    held = seat_yield(figurations=planned, owners=owners)
    marked = mark_yield(owners=owners, figurations=held)
    assert not _seat(held, 3, _U).first_bar_hold and "yield" not in marked.turns[1].mark
    assert held_handoffs(owners=marked, figurations=held) == (3,)


def check_a_runner_or_tacet_seat_cannot_carry_the_hold() -> None:
    """REJECT: the hold is a sounding non-runner's -- the runner runs, a tacet seat already rests."""
    from common.domain_span_texture import SeatRole
    with pytest.raises(AssertionError, match="a first-bar hold is a sounding non-runner's"):
        SeatRole(part=0, role="R", klass="runner", material="figure", cause=_SPIN, target=72, first_bar_hold=True)
