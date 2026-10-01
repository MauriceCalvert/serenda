"""What a two-voice CONTRACT does to a spin device: which second-voice texture it wears, whether its
carrier swap runs, and whether the break plan's migration may hand the figure over (prelude_break_plan.md
S5.3 B1a; common.constants_two_voice_contract).

The device ISA stamps each spin device's texture from its recipe (`figure_family`, base_recipes.yaml)
and hands the figure between the voices on a trade device's `swap_period_bars`; the break plan's
migration run sinks it into another part. All three are the SWAP-DIALOGUE contract's facts. A
fixed-division piece has one texture for its whole length -- the leaping bass under an unbroken
running line -- and never hands the figure over: that IS the contract, so under it every spin device
wears the leaping bass, no device swaps, and no migration runs (ruled 2026-09-28, prelude_voices.md S9
item 4; nvoice_parts.md S10.6 item 198). The one place its bass still takes the figure is a D.solo whose
drawn solo part is the foundation: a single unaccompanied line, not a hand-over, and not governed here
(nvoice_parts.md S10.6, Q3). The develop schedule (state / descend / ascend per bar) is orthogonal and
untouched: the figure still varies across the ground, it just never changes hands.

Pure functions of (contract, recipe field); the swap-dialogue answers are byte-identical to the
recipe's own, so the `prelude` genre is unchanged by construction.
"""
from __future__ import annotations

from common.constants import FIGURE_FAMILY_LEAPBASS
from common.constants_two_voice_contract import (
    CONTRACT_FIXED_LEAPING_BASS,
    CONTRACTS,
    CONTRACTS_BUILT,
)

# The spin texture of a fixed-division piece (realizer.spun_leapbass).
LEAPING_BASS_FAMILY: str = FIGURE_FAMILY_LEAPBASS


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
    """The spin texture a device wears under *contract*: the recipe's own (else *default*) on the
    swap dialogue, where every device keeps its authored texture; the leaping bass on EVERY spin
    device of a fixed-division piece."""
    assert_contract_built(contract)
    if contract == CONTRACT_FIXED_LEAPING_BASS:
        return LEAPING_BASS_FAMILY
    return recipe_family if recipe_family is not None else default


def swap_period(*, contract: str, recipe_swap: int | None) -> int | None:
    """The carrier-swap period under *contract*: the recipe's on the swap dialogue; None on a
    fixed-division piece, whose figure never hands over."""
    assert_contract_built(contract)
    return None if contract == CONTRACT_FIXED_LEAPING_BASS else recipe_swap


def admits_migration(*, contract: str) -> bool:
    """Whether the break plan's MIGRATION run may hand the figure to another part under *contract*: on the
    swap dialogue, yes; on a fixed-division piece, never -- the contract wins (ruled 2026-09-28,
    prelude_voices.md S9 item 4; item 198). It decides the migration and nothing else: the carrier swap is
    `swap_period`'s, and a D.solo whose drawn solo part is the foundation still seats the figure there (a
    single unaccompanied line, not a migration; nvoice_parts.md S10.6, Q3)."""
    assert_contract_built(contract)
    return contract != CONTRACT_FIXED_LEAPING_BASS
