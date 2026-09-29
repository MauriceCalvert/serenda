"""The owner laws' inputs: the `period_pair` clock and the owner PARTS a texture preset's selectors name.

Split out of `planner.device_schedule_owner` (M008; the S2 plan's S2.4 move): `PeriodClock` and
`two_voice_clock`, the N=2 clock whose every value is a reference to its home (RQ2). Beside them, the
resolution of a preset's OWNER SELECTORS (`common.domain_texture_preset.OwnerSelectors`) against the piece's
formation into part indices (docs/Tier3_Design/nvoice_parts.md S4.1): the rotation a tenure law alternates and
the part each device seats. The formation reaches the planner on the scoring (`Scoring.formation`, K2).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from common.constants_two_voice_texture import CARRIER_SWAP_COPRIME_BARS, TWO_VOICE_UPPER_LOWER_RATIO
from common.domain_formation import Formation
from common.domain_scoring import Scoring
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from planner.texture_preset_load import load_texture_preset


@dataclass(frozen=True)
class PeriodClock:
    """The period_pair law's inputs: the per-piece swap period's CDF as ascending (period,
    cumulative) pairs, the upper : lower busy ratio the second turn is ranked by, and the role-period
    coprimality key."""
    periods: tuple[tuple[int, float], ...]
    ratio: float
    coprime: int


def two_voice_clock(*, devices: Mapping[str, DeviceRecipe]) -> PeriodClock:
    """The N=2 clock (RQ2): each value a reference to its existing home. The population is the one
    swap period the device vocabulary states; two would be a population, which N=2 does not have."""
    periods = sorted({r.swap_period_bars for r in devices.values() if r.swap_period_bars is not None})
    assert len(periods) == 1, (
        f"the N=2 owner clock is ONE swap period, the vocabulary's own; base_recipes.yaml states "
        f"{periods}. A second period is an N=3 population and belongs in a TexturePreset (S2).")
    return PeriodClock(periods=((periods[0], 1.0),), ratio=TWO_VOICE_UPPER_LOWER_RATIO,
                       coprime=CARRIER_SWAP_COPRIME_BARS)


@dataclass(frozen=True)
class OwnerParts:
    """A preset's owner selectors resolved to PART indices on one formation: the rotation (first entry leads
    first) and the part a pedal, a develop rosalia, a plain spin and the migration run seat."""
    rotation: tuple[int, ...]
    pedal: int
    develop: int
    spin: int
    migration: int


def owner_parts(*, texture: str, scoring: Scoring) -> OwnerParts:
    """The owner parts of preset *texture* on the formation *scoring* was built from."""
    formation: Formation | None = scoring.formation
    assert formation is not None, (
        "a spun Form plans its owners on the piece's formation, but this scoring carries none; score the piece "
        "from its formation binding (driver_scoring.scoring_from_formation)")
    sel = load_texture_preset(name=texture).owners
    return OwnerParts(rotation=tuple(formation.select(s) for s in sel.rotation), pedal=formation.select(sel.pedal),
                      develop=formation.select(sel.develop), spin=formation.select(sel.spin),
                      migration=formation.select(sel.migration))
