"""What a two-voice CONTRACT does to a spin device: which second-voice texture it wears, whether its
carrier swap runs, and whether the break plan's migration may hand the figure over (prelude_break_plan.md
S5.3 B1a; common.constants_two_voice_contract).

The device ISA stamps each spin device's texture from its recipe (`figure_family`, base_recipes.yaml)
and hands the figure between the voices on a trade device's `swap_period_bars`; the break plan's
migration run sinks it into another part. All three are the SWAP-DIALOGUE contract's facts, and the swap
dialogue is the one built contract: every answer below is the recipe's own. The fixed-division leaping bass,
which overrode all three, was deleted with the praeludium (operator 2026-11-25). The functions stay the one
place a contract decides these, so a contract built later changes them here and nowhere else.

Pure functions of (contract, recipe field).
"""
from __future__ import annotations

from common.constants_two_voice_contract import CONTRACTS, CONTRACTS_BUILT


def assert_contract_built(contract: str) -> None:
    """Refuse an unknown contract, or one named in the alphabet but not yet rendered (L021)."""
    assert contract in CONTRACTS, (
        f"unknown two-voice contract {contract!r}; the contracts are {sorted(CONTRACTS)} "
        f"(common.constants_two_voice_contract). Fix the genre file's `contract:`.")
    assert contract in CONTRACTS_BUILT, (
        f"two-voice contract {contract!r} is in the alphabet but not built: the engine renders "
        f"{sorted(CONTRACTS_BUILT)} today; the interlocked bass engine's line (step B1b of "
        f"docs/Tier3_Design/prelude_break_plan.md) was retired by the operator's ear on 2026-09-16. "
        f"Name a built contract in the genre file.")


def spin_family(*, contract: str, recipe_family: str | None, default: str) -> str:
    """The spin texture a device wears under *contract*: the recipe's own, else *default*."""
    assert_contract_built(contract)
    return recipe_family if recipe_family is not None else default


def swap_period(*, contract: str, recipe_swap: int | None) -> int | None:
    """The carrier-swap period under *contract*: the recipe's."""
    assert_contract_built(contract)
    return recipe_swap


def admits_migration(*, contract: str) -> bool:
    """Whether the break plan's MIGRATION run may hand the figure to another part under *contract*: on the swap
    dialogue, yes. It decides the migration and nothing else: the carrier swap is `swap_period`'s."""
    assert_contract_built(contract)
    return True
