"""`device_family`: the figure family a device wears, read BEFORE any span exists (#0527).

The body planner must know where the seam pivot will fire, and the pivot fires by the outgoing bar's
family, so the family is a pure function of (recipe, contract): the held pedal for a pedal-policy
device, else the contract's spin texture (`spin_family`). Checked over the REAL recipes under every
built contract. Falsifiable: a pedal recipe's `spin_family` answer is NOT the pedal (its recipe names no
family, so spin_family would dress it in the spin default) -- so a `device_family` that forgot the
pedal branch fails here, and the spin answers are not all the pedal either.
"""
from common.constants import FIGURE_FAMILY_PEDAL
from common.constants_two_voice_contract import TWO_VOICE_CONTRACTS_BUILT
from composition_model.device_schedule_geometry import recipes
from device_schedule.device_schedule_contract import spin_family
from device_schedule.device_schedule_device_isa import _SPUN, POLICY_PEDAL, device_family
from device_schedule.device_schedule_recipe_types import DeviceRecipe


def _by_policy(*, pedal: bool) -> list[DeviceRecipe]:
    return [r for r in recipes().devices.values() if (r.policy == POLICY_PEDAL) == pedal]


def check_a_pedal_device_wears_the_pedal_under_every_contract() -> None:
    pedals: list[DeviceRecipe] = _by_policy(pedal=True)
    assert pedals, "base_recipes.yaml holds no pedal-policy device: the fixture binds nothing"
    for contract in sorted(TWO_VOICE_CONTRACTS_BUILT):
        for recipe in pedals:
            assert device_family(recipe=recipe, contract=contract) == FIGURE_FAMILY_PEDAL, (
                recipe.name, contract)
            # The must-reject: the spin texture alone would NOT answer the pedal here.
            assert spin_family(contract=contract, recipe_family=recipe.figure_family,
                               default=_SPUN) != FIGURE_FAMILY_PEDAL, (recipe.name, contract)


def check_every_other_device_wears_its_spin_family() -> None:
    others: list[DeviceRecipe] = _by_policy(pedal=False)
    assert others, "base_recipes.yaml holds no non-pedal device: the fixture binds nothing"
    for contract in sorted(TWO_VOICE_CONTRACTS_BUILT):
        for recipe in others:
            family: str = device_family(recipe=recipe, contract=contract)
            assert family == spin_family(contract=contract, recipe_family=recipe.figure_family,
                                         default=_SPUN), (recipe.name, contract)
            assert family != FIGURE_FAMILY_PEDAL, (recipe.name, contract)
