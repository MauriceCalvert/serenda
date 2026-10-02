"""The SWELL's co-run: where its panel is placed, whether it runs, which way, and what the trace says (stage A3b,
`output/nvoice_parts/a3b/design.md` S2.1, S2.3, S2.4).

- `place_swell`: the block a drawn swell's panel takes, and the provisional why. A preset that lists no co-run cause,
  or a member whose swell is no co-run (865's figure fill, 899's trills), keeps the LEGACY placement behind the probe
  gate, unrealised (S9 Q1, Q2); otherwise the co-run placement -- `break_plan.swell_block` over the CARRIERS alone
  (`corun_carriers`: a spin device whose second voice sounds), no probe gate.
- `panel_outcome`: the outcome once the climax sustain has widened the panel; shorter than `CORUN_MIN_BARS` it is
  placed and inert.
- `realise_swell`: the comma's precedence (critique 2's N2, after the phrase plan): a realised panel of n bars whose
  last bar closes a phrase V -> I or vii -> I yields where a comma's approach (one bar back at most) could leave it
  fewer than `CORUN_MIN_BARS` running bars.
- `corun_direction`: the co-run's direction, the member's relation times the runner's planned net travel; the runner
  HOLDS under 2 semitones (strictly) and the member's own sign applies.
- `swell_clause`: the trace's words for every outcome (D003).

Deterministic: no RNG.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from common.constants_phrase_grammar import PHRASE_CLOSES
from common.constants_texture import CORUN_MIN_BARS
from common.domain_break_plan import (SWELL_WHY_BREATH, SWELL_WHY_CARRIER, SWELL_WHY_GRAMMAR, SWELL_WHY_MEMBER,
                                      SWELL_WHY_PACE, SWELL_WHY_PRESET,
                                      SWELL_WHY_REALISED, SWELL_WHY_SHORT, SwellOutcome)
from common.domain_corun import CoRunMaterial
from device_schedule.device_schedule_recipe_types import Recipes
from planner.break_plan import PlannedEvent, swell_block
from planner.phrase_plan import Phrase
from planner.swell_corun_grammar import MECHANISM_CO_RUN, MECHANISM_SAYS, SwellMember
from planner.swell_corun_pace import pace_fits
# The runner HOLDS where its planned seats travel less than this over the turn (design S2.3, critique 2's n4).
_HOLDS_UNDER: int = 2
_SOLO_OP: str = "solo"
_SPIN_POLICY: str = "spin"
# The phrase plan's closes a comma breathes on: V -> I and vii -> I (the plan's own statement of BR's comma).
_COMMA_CLOSES: frozenset[str] = frozenset(name for name, pair, _w in PHRASE_CLOSES if pair in ((5, 1), (7, 1)))
_UNREALISED_SAYS: dict[str, str] = {
    SWELL_WHY_MEMBER: "the member's swell is {mechanism}", SWELL_WHY_PRESET: "the preset lists no co-run cause",
    SWELL_WHY_GRAMMAR: "the slice ships no co-run grammar",
    SWELL_WHY_CARRIER: "no climax-eligible block carries a second voice", SWELL_WHY_SHORT: "a {bars}-bar panel",
    SWELL_WHY_PACE: "a {bars}-bar panel cannot hold the member's classes in order",
    SWELL_WHY_BREATH: "the comma at b{last} keeps its breath"}


def corun_carriers(recipes: Recipes) -> frozenset[str]:
    """The devices a co-run may run over: a spin device whose second voice sounds (never `D.solo`, never `D.pedal`)."""
    return frozenset(name for name, d in recipes.devices.items() if d.policy == _SPIN_POLICY and d.harmony.op != _SOLO_OP)


def place_swell(*, blocks: list[tuple[int, int, str]], swell: PlannedEvent, total_bars: int,
                member: SwellMember | None, causes: frozenset[str], carriers: frozenset[str],
                probe_diminishes: bool) -> tuple[int | None, str]:
    """(the climax block a drawn *swell* places, or None; the provisional why) -- module docstring. *member* is the
    swell member's co-run row, read only where the preset lists a co-run cause; None there means the slice ships no
    co-run grammar, and the legacy placement stands."""
    legacy: str | None = SWELL_WHY_PRESET if not causes else SWELL_WHY_GRAMMAR if member is None else (
        SWELL_WHY_MEMBER if member.mechanism != MECHANISM_CO_RUN else None)
    if legacy is not None:
        gated = swell_block(blocks=blocks, crest_bar=swell.bar, total_bars=total_bars) if probe_diminishes else None
        return gated, legacy
    carrying: list[int] = [i for i, (_s, _b, dev) in enumerate(blocks) if dev in carriers]
    found = swell_block(blocks=[blocks[i] for i in carrying], crest_bar=swell.bar, total_bars=total_bars)
    return (None, SWELL_WHY_CARRIER) if found is None else (carrying[found], SWELL_WHY_REALISED)


def panel_outcome(*, why: str, member: str, blocks: list[tuple[int, int, str]], climax: int | None,
                  classes: tuple[str, ...] = ()) -> SwellOutcome:
    """The outcome over the WIDENED tiling (*blocks* after the climax sustain): the panel is the climax block. A
    realised panel shorter than `CORUN_MIN_BARS`, or one that cannot hold the member's bar *classes* by the pace's
    compression rule (`swell_corun_pace.pace_fits`), is placed and inert, traced."""
    panel: tuple[int, int] | None = None if climax is None else blocks[climax][:2]
    short: bool = why == SWELL_WHY_REALISED and panel is not None and panel[1] < CORUN_MIN_BARS
    unfit: bool = why == SWELL_WHY_REALISED and not short and not pace_fits(sequence=classes, bars=panel[1])
    final: str = SWELL_WHY_SHORT if short else SWELL_WHY_PACE if unfit else why
    return SwellOutcome(realised=final == SWELL_WHY_REALISED, panel=panel, member=member, why=final)


def realise_swell(*, outcome: SwellOutcome, phrases: Sequence[Phrase]) -> SwellOutcome:
    """The comma's precedence over a realised panel (module docstring); any other outcome is returned unchanged."""
    if not outcome.realised:
        return outcome
    first, bars = outcome.panel
    closes: bool = any(p.start_bar + p.bars - 1 == first + bars - 1 and p.close_name in _COMMA_CLOSES for p in phrases)
    yields: bool = closes and bars - 1 < CORUN_MIN_BARS
    return replace(outcome, realised=False, why=SWELL_WHY_BREATH) if yields else outcome


def corun_direction(*, member: SwellMember, seat_first: int, seat_last: int) -> int:
    """+1 / -1: the member's relation times the sign of the runner's net planned travel, or its own sign where the
    runner holds."""
    assert member.mechanism == MECHANISM_CO_RUN, f"{member.work}: a {member.mechanism} swell has no co-run direction"
    travel: int = seat_last - seat_first
    return member.sign if abs(travel) < _HOLDS_UNDER else member.relation * (1 if travel > 0 else -1)


def swell_clause(*, swell: PlannedEvent, outcome: SwellOutcome, member: SwellMember | None, voice: int | None,
                 material: CoRunMaterial | None) -> str:
    """The trace's account of a swell (the BREAK node and the `L2b` line, D003). The `L2b` line is traced at the
    placement, before any texture exists: there a realised swell names its panel alone (*voice*, *material* None)."""
    head: str = f"swell@b{swell.bar} x{swell.run}"
    if not outcome.realised:
        last: int = 0 if outcome.panel is None else outcome.panel[0] + outcome.panel[1] - 1
        bars: int = 0 if outcome.panel is None else outcome.panel[1]
        says: str = _UNREALISED_SAYS[outcome.why].format(
            mechanism="" if member is None else MECHANISM_SAYS[member.mechanism], bars=bars, last=last)
        return f"{head} (unrealised: {says})"
    first, run = outcome.panel
    if voice is None or material is None:
        return f"{head} (co-run b{first}-{first + run - 1})"
    way: str = "rising" if material.direction > 0 else "falling"
    return f"{head} (co-run b{first}-{first + run - 1}: v{voice}, {member.work}'s {' '.join(material.pace)}, {way})"
