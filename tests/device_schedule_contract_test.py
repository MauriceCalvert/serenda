"""Falsifiable tests for the two-voice contract's effect on a spin device (device_schedule_contract).

The swap dialogue must leave every recipe answer byte-identical (the `prelude` genre's guarantee); an
unbuilt or unknown contract must be refused by name. (The fixed-division contract went with the praeludium,
2026-11-25.)

The swap itself is the OWNER PLANNER's (planner.device_schedule_owner): the contract zeroes it in
the owner schedule, and the device ISA runs the owners it is handed. So the trade checks plan the
schedule under each contract and feed its owners to `realise_device` -- a contract gate broken in
the planner hands the figure over, and the ISA's spans show it.
"""
import pytest

from common.constants_two_voice_contract import (
    CONTRACT_INTERLOCKED_BASS_ENGINE,
    CONTRACT_SWAP_DIALOGUE,
    CONTRACTS_BUILT,
)
from common.constants_texture import OWNER_CAUSE_SWAP_TURN
from common.domain_owner_schedule import OwnerSchedule
from common.domain_subject import GestureCell
from common.formation_load import load_formation
from device_schedule.device_schedule_contract import (
    admits_migration, assert_contract_built, spin_family, swap_period,
)
from device_schedule.device_schedule_device_isa import realise_device
from device_schedule.device_schedule_grammar_recipes import load_recipes
from planner.device_schedule_owner import plan_owner_schedule
from planner.owner_clock import OwnerParts

# The piece frame the owner planner places the press bar in: round(32 * 0.65) = b21, past both
# trade fixtures, so neither sees the escalation.
_TOTAL: int = 32
# The N=2 owner parts on keyboard_2 (K2): part 0 the first part (the soprano), part 1 the foundation.
_FORMATION = load_formation("keyboard_2")
_PARTS: OwnerParts = OwnerParts(rotation=(0, 1), pedal=0, develop=0, spin=0, migration=1)


def _cell() -> GestureCell:
    return GestureCell(intervals=(1, 1, -2), durations=(1, 1, 1, 1))


def _trade_owners(*, bars: int, contract: str) -> OwnerSchedule:
    """The owner schedule over one D.trade block of *bars* from b1 under *contract*."""
    return plan_owner_schedule(
        blocks=((1, bars, "D.trade"),), devices=load_recipes().devices, contract=contract,
        total_bars=_TOTAL, migration=None, solo_part=0, parts=_PARTS, seed=1)


def _owners(schedule: OwnerSchedule, *, bars: int) -> tuple[int, ...]:
    """The schedule's owner parts over b1..*bars*: what the device ISA runs, as the model hands them (K3)."""
    return schedule.owners(start=1, bars=bars)


def check_swap_dialogue_keeps_the_recipe_answers():
    assert spin_family(contract=CONTRACT_SWAP_DIALOGUE, recipe_family="spun_parallel", default="spun_dialogue") == "spun_parallel"
    assert spin_family(contract=CONTRACT_SWAP_DIALOGUE, recipe_family=None, default="spun_dialogue") == "spun_dialogue"
    assert swap_period(contract=CONTRACT_SWAP_DIALOGUE, recipe_swap=2) == 2
    assert swap_period(contract=CONTRACT_SWAP_DIALOGUE, recipe_swap=None) is None


def check_unknown_and_unbuilt_contracts_are_refused_by_name():
    with pytest.raises(AssertionError, match="unknown two-voice contract"):
        assert_contract_built("bogus")
    with pytest.raises(AssertionError, match="not built"):
        assert_contract_built(CONTRACT_INTERLOCKED_BASS_ENGINE)


def check_the_swap_dialogue_admits_a_migration():
    """The migration is the contract's to admit: the swap dialogue admits the break plan's migration run; every
    built contract answers, and an unknown or unbuilt one is refused by name, as `swap_period` refuses it. `swap_period` keeps its own answers (checked above): the
    carrier swap and the migration are two hand-offs, tied by no ruling."""
    assert admits_migration(contract=CONTRACT_SWAP_DIALOGUE) is True
    assert {c: admits_migration(contract=c) for c in CONTRACTS_BUILT} == {CONTRACT_SWAP_DIALOGUE: True}
    with pytest.raises(AssertionError, match="unknown two-voice contract"):
        admits_migration(contract="bogus")
    with pytest.raises(AssertionError, match="not built"):
        admits_migration(contract=CONTRACT_INTERLOCKED_BASS_ENGINE)


def check_a_trade_under_the_swap_dialogue_still_alternates():
    r = load_recipes()
    schedule = _trade_owners(bars=4, contract=CONTRACT_SWAP_DIALOGUE)
    assert {t.cause for t in schedule.turns} == {OWNER_CAUSE_SWAP_TURN}, (
        f"the swap dialogue keeps the trade's carrier swap, got {schedule.turns}")
    specs = realise_device(
        recipe=r.device("D.trade"), start_bar=1, bars=4, key="C", cell=_cell(),
        progression=(1, 4, 5, 6), owners=_owners(schedule, bars=4), foundation=_FORMATION.foundation(),
        contract=CONTRACT_SWAP_DIALOGUE)
    parts = [s.lead_part for s in specs]
    assert parts[0] == _FORMATION.first_in_order() and any(p == _FORMATION.foundation() for p in parts)
    assert all(s.figure_family == "spun_dialogue" for s in specs)
