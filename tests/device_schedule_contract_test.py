"""Falsifiable tests for the two-voice contract's effect on a device-schedule piece
(device_schedule_contract).

The swap dialogue must leave every recipe answer byte-identical (the `prelude` genre's guarantee);
the fixed-division contract must put the leaping bass on every spin device and stop the carrier
swap without losing the develop schedule; the interlocked engine must open the walked chain on the
held tonic pedal and touch nothing else; an unknown contract must be refused by name.
"""
import pytest

from common.constants_two_voice_contract import (
    CONTRACT_FIXED_LEAPING_BASS,
    CONTRACT_INTERLOCKED_BASS_ENGINE,
    CONTRACT_SWAP_DIALOGUE,
)
from common.domain_subject import GestureCell
from device_schedule.device_schedule_contract import (
    LEAPING_BASS_FAMILY, OPENING_PEDAL_DEVICE, assert_known_contract, spin_family, swap_period,
    with_opening_pedal,
)
from device_schedule.device_schedule_device_isa import realise_device
from device_schedule.device_schedule_grammar_recipes import load_recipes

_TOTAL: int = 32
_WALK: list[str] = ["D.trade", "D.sequence.down", "D.close"]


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


def check_the_interlocked_engine_keeps_every_device_texture_and_swap():
    """Step 1 changes the OPENING only. REJECTS an interlocked contract that re-textures or unswaps
    the body the way the fixed division does."""
    assert spin_family(contract=CONTRACT_INTERLOCKED_BASS_ENGINE, recipe_family="spun_parallel", default="spun_dialogue") == "spun_parallel"
    assert spin_family(contract=CONTRACT_INTERLOCKED_BASS_ENGINE, recipe_family=None, default="spun_dialogue") == "spun_dialogue"
    assert swap_period(contract=CONTRACT_INTERLOCKED_BASS_ENGINE, recipe_swap=2) == 2


def check_only_the_interlocked_engine_opens_on_the_tonic_pedal():
    """REJECTS a prefix under any other contract (it would re-roll `prelude` and `toccata_prelude`)
    and a prefix that replaces or reorders the walked chain instead of preceding it."""
    assert with_opening_pedal(contract=CONTRACT_INTERLOCKED_BASS_ENGINE, devices=list(_WALK)) == [OPENING_PEDAL_DEVICE, *_WALK]
    assert with_opening_pedal(contract=CONTRACT_SWAP_DIALOGUE, devices=list(_WALK)) == _WALK
    assert with_opening_pedal(contract=CONTRACT_FIXED_LEAPING_BASS, devices=list(_WALK)) == _WALK
    with pytest.raises(AssertionError, match="ending on D.close"):
        with_opening_pedal(contract=CONTRACT_INTERLOCKED_BASS_ENGINE, devices=["D.trade"])


def check_unknown_contracts_are_refused_by_name():
    with pytest.raises(AssertionError, match="unknown two-voice contract"):
        assert_known_contract("bogus")
    with pytest.raises(AssertionError, match="unknown two-voice contract"):
        spin_family(contract="slow_bass", recipe_family=None, default="spun_dialogue")


def check_the_opening_pedal_is_a_state_spin_of_the_figure_over_the_held_tonic():
    """The recipe the contract prepends realises as ONE soprano-led span of the drawn cell in the
    spun_pedal texture holding degree 1. REJECTS the VM gather's shape (figure_family `pedal`, the
    generic arpeggio, no cell) and a spec that forgets the held degree."""
    r = load_recipes()
    recipe = r.device(OPENING_PEDAL_DEVICE)
    assert recipe.policy == "spin" and recipe.harmony.op == "pedal" and recipe.harmony.degree == 1
    specs = realise_device(
        recipe=recipe, start_bar=1, bars=3, key="C", cell=_cell(), progression=(1, 4, 1),
        total_bars=_TOTAL, contract=CONTRACT_INTERLOCKED_BASS_ENGINE)
    assert len(specs) == 1
    (spec,) = specs
    assert spec.figure_family == "spun_pedal" and spec.spun_cell == _cell()
    assert spec.lead_role == "soprano" and spec.spun_develop is None and spec.pedal_degree == 1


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
