"""WHO carries the running figure, bar by bar: a spun-path Form's owner schedule, planned before any
span exists (prelude_voices.md S4.4, S10 S1.0 C3).

Two TENURE LAWS build it:

- `period_pair` (device_schedule, `plan_owner_schedule`): ONE per-piece swap period P, drawn by
  inverse CDF from the clock population on its own salted stream (`SEED_AXIS_OWNER_PERIOD_SALT`).
  Per trade block the soprano turn takes P and the bass turn `bass_led_bars(P)`, the period
  halving once at the piece's press bar, each block restarting on the soprano; the break plan's
  migration run sinks the figure into the bass; a D.solo block takes the per-piece solo register;
  a develop rosalia, a plain spin and a pedal keep the soprano. A contract that zeroes the swap
  (`fixed_leaping_bass`) leaves a trade one plain run.
- `even_split` (prelude_arch): the phase bank's SPIN cut into near-equal turns, alternating by
  segment index from the soprano. It draws nothing.

At N=2 the clock population is ONE POINT, the vocabulary's own swap period (base_recipes.yaml
`swap_period_bars`, the corpus median), so P is the same for any draw and the schedule is the
pre-S1.0 arithmetic exactly -- a D018 debt (an axis identical at every seed) that S2's N=3 rows
retire. The draw is on a FRESH stream and never touches content_rng (A005).

Moved here from the device ISA, which now reads the owners it is handed and computes none:
`press_bar`, `swap_roles`, `migrate` (now the `migrated` test) and `bass_led_bars`. The corpus
ratio and the coprimality key are PARAMETERS of the law (`PeriodClock`), handed in from their
homes (`constants_two_voice_texture`, RQ2) rather than globals the arithmetic reaches for.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import gcd

from axis_draw.axis_streams import axis_rng
from close.close_length import inverse_cdf
from common.constants import (
    FIGURATION_LEAD_BASS,
    FIGURATION_LEAD_SOPRANO,
    SEED_AXIS_OWNER_PERIOD_SALT,
)
from common.constants_texture import (
    OWNER_CAUSE_DEVELOP,
    OWNER_CAUSE_MIGRATION,
    OWNER_CAUSE_PEDAL,
    OWNER_CAUSE_PHASE,
    OWNER_CAUSE_SOLO,
    OWNER_CAUSE_SPIN,
    OWNER_CAUSE_SWAP_TURN,
)
from common.constants_two_voice_texture import CARRIER_SWAP_COPRIME_BARS, TWO_VOICE_UPPER_LOWER_RATIO
from common.domain_span_texture import OwnerSchedule, OwnerTurn, of_bars
from device_schedule.device_schedule_contract import swap_period
from device_schedule.device_schedule_device_isa import (
    DEVELOP_STATE,
    HARMONY_OP_SOLO,
    POLICY_PEDAL,
    POLICY_SPIN,
)
from device_schedule.device_schedule_recipe_types import DeviceRecipe


@dataclass(frozen=True)
class PeriodClock:
    """The period_pair law's inputs: the per-piece swap period's CDF as ascending (period,
    cumulative) pairs, the upper : lower busy ratio the bass turn is ranked by, and the role-period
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


def press_bar(*, halves_at: float | None, total_bars: int) -> int | None:
    """The absolute bar at which the carrier-swap period HALVES, or None if it does not.

    The escalation is the PIECE's, not the block's: the corpus fixes one exchange period per piece
    and halves it once, at the intensification (opening_dossier two_voice). So the fraction is read
    against the whole piece and a trade block simply finds out whether that bar falls inside it --
    a piece whose walk draws two D.trade blocks escalates ONCE, in whichever block holds the bar."""
    if halves_at is None:
        return None
    assert 0.0 < halves_at < 1.0, (
        f"swap_halves_at {halves_at} is not a fraction of the piece strictly inside (0, 1); fix the "
        f"trade recipe in base_recipes.yaml")
    # The AUTHORED halving (swap_halves_at 0.65) is carried at N=2 as stated D018 debt (prelude_voices.md
    # S4.4), moved verbatim from the device ISA by S1.0 C3 so the prelude stays note-identical; S2's N=3
    # clock sets halving None.
    return max(1, round(total_bars * halves_at))  # lawcheck: L028 the authored halving, carried N=2 debt (S4.4)


def bass_led_bars(*, period: int, ratio: float, coprime: int) -> int:
    """How many bars the BASS-led turn runs against a soprano-led turn of *period*: the turn nearest
    the corpus upper : lower busy *ratio* whose ROLE PERIOD stays coprime to *coprime*.

    Two preferences, in this order. Section 5.18 measured 100% of this engine's 85 verbatim bar
    pairs sharing (planned root, led role, bar index mod 4) when the role period was ``2 * swap`` = 4
    and the peer's rhythm cycle was also 4 -- periods sharing a factor LOCK -- and 13 of 65 once the
    turn was asymmetric (section 5.24). So a role period ``period + bass`` coprime to *coprime* is
    preferred, and the ratio picks among the survivors: a swap of 2 gives a bass turn of 1 and a
    role period of 3; a swap of 4 gives 2 and 6 (7 would share the key).

    It RANKS rather than gates, because a gate here can empty: at the escalation the period halves
    to 1, and a one-bar soprano turn admits only a one-bar bass turn, role period 2. Never zero, and
    never longer than the soprano turn: a swap that never hands over is not a swap, and a bass turn
    outrunning the soprano's would invert the ratio this exists to state."""
    wanted: float = period / ratio
    return min(range(1, period + 1), key=lambda b: (gcd(period + b, coprime) != 1, abs(b - wanted), b))


def swap_roles(
    *, bars: int, swap: int, start_bar: int, halve_from: int | None, ratio: float, coprime: int,
) -> list[str]:
    """The per-bar owner across one carrier-swap block, from the soprano: alternating every turn,
    the bass turn `bass_led_bars` of the soprano's, the period halving once from *halve_from*. A turn
    that STRADDLES *halve_from* keeps the old period -- the new one starts at the first exchange at or
    after it, since clamping would sound an early swap, an artefact of the arithmetic."""
    roles: list[str] = []
    bar, remaining, role = start_bar, bars, FIGURATION_LEAD_SOPRANO
    while remaining > 0:
        period: int = swap if halve_from is None or bar < halve_from else max(1, swap // 2)
        turn: int = (period if role == FIGURATION_LEAD_SOPRANO
                     else bass_led_bars(period=period, ratio=ratio, coprime=coprime))
        chunk: int = min(turn, remaining)
        roles.extend([role] * chunk)
        bar += chunk
        remaining -= chunk
        role = FIGURATION_LEAD_BASS if role == FIGURATION_LEAD_SOPRANO else FIGURATION_LEAD_SOPRANO
    return roles


def migrated(*, bar: int, migration: tuple[int, int] | None) -> bool:
    """Whether *bar* lies in the break plan's MIGRATION run `(first bar, bars)` (prelude_break_plan.md
    A2), where the figure sinks into the bass whatever the swap says. The run lifts the "bass turn
    never outruns the soprano's" contract for a migration piece only (operator decision 4: Bach's
    per-piece lower-busier share disperses at X2/df 5.6-8, so a bass-led section is his)."""
    return migration is not None and migration[0] <= bar < migration[0] + migration[1]


def plan_owner_schedule(
    *, blocks: Sequence[tuple[int, int, str]], devices: Mapping[str, DeviceRecipe], contract: str,
    total_bars: int, migration: tuple[int, int] | None, solo_role: str, seed: int,
) -> OwnerSchedule:
    """The `period_pair` owner schedule over the device walk's *blocks* -- plan_break's OUTPUT
    blocks, `(start, bars, device)`, contiguous -- as the device ISA realises them."""
    assert blocks and all(a[0] + a[1] == b[0] for a, b in zip(blocks, blocks[1:])), (
        f"the owner schedule is planned over contiguous body blocks, got {list(blocks)}")
    clock: PeriodClock = two_voice_clock(devices=devices)
    period: int = inverse_cdf(cdf=clock.periods, u=axis_rng(seed=seed, salt=SEED_AXIS_OWNER_PERIOD_SALT).random())
    bars_of: list[tuple[str, str]] = [
        pair for start, bars, device in blocks
        for pair in _block_owners(recipe=devices[device], start=start, bars=bars, period=period, clock=clock,
                                  contract=contract, total_bars=total_bars, migration=migration,
                                  solo_role=solo_role)]
    return of_bars(first_bar=blocks[0][0], owners=[o for o, _c in bars_of], causes=[c for _o, c in bars_of])


def _block_owners(
    *, recipe: DeviceRecipe, start: int, bars: int, period: int, clock: PeriodClock, contract: str,
    total_bars: int, migration: tuple[int, int] | None, solo_role: str,
) -> list[tuple[str, str]]:
    """One block's (owner, cause) per bar, by the device's own vocabulary."""
    assert recipe.policy in (POLICY_SPIN, POLICY_PEDAL), (
        f"device {recipe.name!r} at bar {start} is policy {recipe.policy!r}: only a spin or a pedal "
        f"device owns body bars (a cadence device is the close's)")
    if recipe.policy == POLICY_PEDAL:
        return [(FIGURATION_LEAD_SOPRANO, OWNER_CAUSE_PEDAL)] * bars
    if recipe.swap_period_bars is not None:
        swap: int | None = swap_period(contract=contract, recipe_swap=period)
        cause: str = OWNER_CAUSE_SPIN if swap is None else OWNER_CAUSE_SWAP_TURN
        roles: list[str] = [FIGURATION_LEAD_SOPRANO] * bars if swap is None else swap_roles(
            bars=bars, swap=swap, start_bar=start, ratio=clock.ratio, coprime=clock.coprime,
            halve_from=press_bar(halves_at=recipe.swap_halves_at, total_bars=total_bars))
        return [(FIGURATION_LEAD_BASS, OWNER_CAUSE_MIGRATION) if migrated(bar=start + i, migration=migration)
                else (role, cause) for i, role in enumerate(roles)]
    if recipe.develop != DEVELOP_STATE:
        return [(FIGURATION_LEAD_SOPRANO, OWNER_CAUSE_DEVELOP)] * bars
    if recipe.harmony.op == HARMONY_OP_SOLO:
        return [(solo_role, OWNER_CAUSE_SOLO)] * bars
    return [(FIGURATION_LEAD_SOPRANO, OWNER_CAUSE_SPIN)] * bars


def even_split(*, start_bar: int, total: int, turn_bars: int) -> tuple[OwnerTurn, ...]:
    """The phase bank's SPIN turns (`even_split`): *total* bars cut into max(2, round(total /
    turn_bars)) contiguous near-equal turns -- the LATER turns take the remainder, so the first swap
    falls as early as the bar count allows -- alternating soprano / bass by index from the soprano,
    every cause `phase`. A spin always trades hands at least once. It draws nothing."""
    assert total >= 2 and turn_bars >= 1, (
        f"a phase-bank spin of {total} bars (turns of ~{turn_bars}) cannot trade hands: even_split "
        f"needs at least two bars and a positive turn length")
    parts: int = max(2, round(total / turn_bars))
    base, extra = divmod(total, parts)  # lawcheck: L028 dividing a BAR count into segment bar counts
    turns: list[OwnerTurn] = []
    bar: int = start_bar
    for i in range(parts):
        bars: int = base + (1 if i >= parts - extra else 0)  # lawcheck: L028 remainder distribution over segment indices
        owner: str = FIGURATION_LEAD_SOPRANO if i % 2 == 0 else FIGURATION_LEAD_BASS  # lawcheck: L028 alternation index, not a quantity
        turns.append(OwnerTurn(start=bar, bars=bars, owner=owner, cause=OWNER_CAUSE_PHASE))
        bar += bars
    return tuple(turns)
