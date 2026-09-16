"""What a two-voice CONTRACT does to a device-schedule piece: which second-voice texture a spin
device wears, whether its carrier swap runs, and what the walked chain opens on
(prelude_break_plan.md S5.3 B1; common.constants_two_voice_contract).

The device ISA stamps each spin device's texture from its recipe (`figure_family`, base_recipes.yaml)
and hands the figure between the voices on a trade device's `swap_period_bars`. Both are the
SWAP-DIALOGUE contract's facts. A fixed-division piece has one texture for its whole length --
the leaping bass under an unbroken running line -- and never hands the figure over: that IS the
contract, so under it every spin device wears the leaping bass and no device swaps. The develop
schedule (state / descend / ascend per bar) is orthogonal and untouched: the figure still varies
across the ground, it just never changes hands.

The interlocked bass engine (the pedal-prelude line, B1b step 1) keeps every walked device's own
texture and swap, and OPENS the piece on a held tonic pedal: `D.pedal.tonic`, the drawn figure over
the tonic in the bass, prepended to the chain the walk and the #0207 gather already decided. The
corpus's tonic-pedal openings (BWV 846, 860, 861, 872, 865; prelude_break_plan.md S5.3 B1) all run
the piece's own figure over the tonic from bar 1 and go on into the body; four of the five hold the
tonic into a third bar, which is the recipe's span.

Pure functions of (contract, recipe field | walked chain); the swap-dialogue and fixed-division
answers are byte-identical to what they were, so `prelude` and `toccata_prelude` are unchanged by
construction.
"""
from __future__ import annotations

from common.constants_two_voice_contract import (
    CONTRACT_FIXED_LEAPING_BASS,
    CONTRACT_INTERLOCKED_BASS_ENGINE,
    TWO_VOICE_CONTRACTS,
)

# The spin texture of a fixed-division piece (realizer.spun_leapbass).
LEAPING_BASS_FAMILY: str = "spun_leapbass"
# The device a pedal-opening contract prepends to the walked chain (base_recipes.yaml: a state spin
# over a tonic pedal in the `spun_pedal` texture).
OPENING_PEDAL_DEVICE: str = "D.pedal.tonic"


def assert_known_contract(contract: str) -> None:
    """Refuse a contract outside the alphabet (L021)."""
    assert contract in TWO_VOICE_CONTRACTS, (
        f"unknown two-voice contract {contract!r}; the contracts are {sorted(TWO_VOICE_CONTRACTS)} "
        f"(common.constants_two_voice_contract). Fix the genre file's `contract:`.")


def spin_family(*, contract: str, recipe_family: str | None, default: str) -> str:
    """The spin texture a device wears under *contract*: the recipe's own (else *default*) on the
    swap dialogue and the interlocked engine, where every device keeps its authored texture; the
    leaping bass on EVERY spin device of a fixed-division piece."""
    assert_known_contract(contract)
    if contract == CONTRACT_FIXED_LEAPING_BASS:
        return LEAPING_BASS_FAMILY
    return recipe_family if recipe_family is not None else default


def swap_period(*, contract: str, recipe_swap: int | None) -> int | None:
    """The carrier-swap period under *contract*: the recipe's on the swap dialogue and the
    interlocked engine; None on a fixed-division piece, whose figure never hands over."""
    assert_known_contract(contract)
    return None if contract == CONTRACT_FIXED_LEAPING_BASS else recipe_swap


def with_opening_pedal(*, contract: str, devices: list[str]) -> list[str]:
    """The walked chain as the piece plays it: *devices* with the held tonic pedal prepended under
    the interlocked engine, *devices* unchanged under every other contract. Applied AFTER the walk
    and the gather, so the rest of the chain is exactly the one the same seed walks as a `prelude`."""
    assert_known_contract(contract)
    assert devices and devices[-1] == "D.close", (
        f"with_opening_pedal expects a walked chain ending on D.close, got {devices!r}; the walk "
        f"(device_schedule_walk) always terminates on the close -- call this on its result")
    if contract != CONTRACT_INTERLOCKED_BASS_ENGINE:
        return devices
    return [OPENING_PEDAL_DEVICE, *devices]
