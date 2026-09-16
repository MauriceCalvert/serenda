"""Falsifiable tests for the two-voice contract's effect on a spin device (device_schedule_contract).

The swap dialogue must leave every recipe answer byte-identical (the `prelude` genre's guarantee);
the fixed-division contract must put the leaping bass on every spin device and stop the carrier
swap without losing the develop schedule; an unbuilt or unknown contract must be refused by name.
"""
import pytest

from common.constants_two_voice_contract import (
    CONTRACT_FIXED_LEAPING_BASS,
    CONTRACT_INTERLOCKED_BASS_ENGINE,
    CONTRACT_SWAP_DIALOGUE,
)
from common.domain_subject import GestureCell
from device_schedule.device_schedule_contract import (
    LEAPING_BASS_FAMILY, assert_contract_built, spin_family, swap_period,
)
from device_schedule.device_schedule_device_isa import realise_device
from device_schedule.device_schedule_grammar_recipes import load_recipes

_TOTAL: int = 32


def _cell() -> GestureCell:
    return GestureCell(intervals=(1, 1, -2), durations=(1, 1, 1, 1))


def check_swap_dialogue_keeps_the_recipe_answers():
    assert spin_family(contract=CONTRACT_SWAP_DIALOGUE, recipe_family="spun_parallel", default="spun_dialogue") == "spun_parallel"
    assert spin_family(contract=CONTRACT_SWAP_DIALOGUE, recipe_family=None, default="spun_dialogue") == "spun_dialogue"
    assert swap_period(contract=CONTRACT_SWAP_DIALOGUE, recipe_swap=2) == 2
    assert swap_period(contract=CONTRACT_SWAP_DIALOGUE, recipe_swap=None) is None


def check_fixed_division_wears_the_leaping_bass_and_never_swaps():
    assert spin_family(contract=CONTRACT_FIXED_LEAPING_BASS, recipe_family="spun_parallel", default="spun_dialogue") == LEAPING_BASS_FAMILY
    assert swap_period(contract=CONTRACT_FIXED_LEAPING_BASS, recipe_swap=2) is None


def check_unknown_and_unbuilt_contracts_are_refused_by_name():
    with pytest.raises(AssertionError, match="unknown two-voice contract"):
        assert_contract_built("bogus")
    with pytest.raises(AssertionError, match="not built"):
        assert_contract_built(CONTRACT_INTERLOCKED_BASS_ENGINE)


def check_a_trade_under_the_fixed_contract_keeps_its_develop_plan_but_never_hands_over():
    r = load_recipes()
    plan = ("state", "state", "descend", "descend", "state", "ascend")
    specs = realise_device(
        recipe=r.device("D.trade"), start_bar=1, bars=6, key="C", cell=_cell(),
        progression=(1, 4, 5, 6, 2, 5), total_bars=_TOTAL, develop_plan=plan,
        contract=CONTRACT_FIXED_LEAPING_BASS)
    assert all(s.lead_role == "soprano" for s in specs), "the fixed division never hands the figure over"
    assert all(s.figure_family == LEAPING_BASS_FAMILY for s in specs)
    assert sum(s.bars for s in specs) == 6
    assert [s.spun_develop for s in specs] == [None, "descend", None, "ascend"], "the develop runs survive"


def check_a_trade_under_the_swap_dialogue_still_alternates():
    r = load_recipes()
    specs = realise_device(
        recipe=r.device("D.trade"), start_bar=1, bars=4, key="C", cell=_cell(),
        progression=(1, 4, 5, 6), total_bars=_TOTAL, contract=CONTRACT_SWAP_DIALOGUE)
    roles = [s.lead_role for s in specs]
    assert roles[0] == "soprano" and any(role == "bass" for role in roles)
    assert all(s.figure_family == "spun_dialogue" for s in specs)
