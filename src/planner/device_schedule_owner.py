"""WHO carries the running figure, bar by bar: a spun-path Form's owner schedule, planned before any
span exists (prelude_voices.md S4.4, S10 S1.0 C3), its owners PARTS of the piece's formation
(docs/Tier3_Design/nvoice_parts.md S4.1, K2), named by the texture preset's selectors
(`planner.owner_clock.owner_parts`).

Two TENURE LAWS build it:

- `period_pair` (device_schedule, `plan_owner_schedule`): ONE per-piece swap period P, drawn by
  inverse CDF from the clock population on its own salted stream (`SEED_AXIS_OWNER_PERIOD_SALT`).
  Per trade block the rotation's first part takes P and its second `bass_led_bars(P)`, the period
  halving once at the piece's press bar, each block restarting on the first part; the break plan's
  migration run sinks the figure into the preset's migration part, on a contract that admits one
  (`admits_migration`); a D.solo block takes the per-piece solo part; a develop rosalia, a plain spin and
  a pedal seat their preset parts. A contract that zeroes the swap (`swap_period` None; none is built since the
  fixed leaping bass went with the praeludium, 2026-11-25) leaves a trade one plain run, and a contract that admits
  no migration REFUSES a run handed in under it.
- `even_split` (prelude_arch): the phase bank's SPIN cut into near-equal turns, alternating by
  segment index from the rotation's first part. It draws nothing.

At N=2 the clock population is ONE POINT, the vocabulary's own swap period (base_recipes.yaml
`swap_period_bars`, the corpus median), so P is the same for any draw and the schedule is the
pre-S1.0 arithmetic exactly -- a D018 debt (an axis identical at every seed) that S2's N=3 rows
retire. The draw is on a FRESH stream and never touches content_rng (A005).

Moved here from the device ISA, which now reads the owners it is handed and computes none:
`press_bar`, `swap_roles`, `migrate` (now the `migrated` test) and `bass_led_bars`. The corpus
ratio and the coprimality key are PARAMETERS of the law (`planner.owner_clock.PeriodClock`), handed in
from their homes (`constants_two_voice_texture`, RQ2) rather than globals the arithmetic reaches for.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from math import gcd

from axis_draw.axis_streams import axis_rng
from close.close_length import inverse_cdf
from common.constants import SEED_AXIS_OWNER_PERIOD_SALT
from common.constants_texture import (
    OWNER_CAUSE_DEVELOP,
    OWNER_CAUSE_MIGRATION,
    OWNER_CAUSE_PEDAL,
    OWNER_CAUSE_PHASE,
    OWNER_CAUSE_SOLO,
    OWNER_CAUSE_SPIN,
    OWNER_CAUSE_SWAP_TURN,
    OWNER_CAUSE_SWELL,
)
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn, of_bars
from device_schedule.device_schedule_contract import admits_migration, swap_period
from device_schedule.device_schedule_device_isa import (
    DEVELOP_STATE,
    HARMONY_OP_SOLO,
    POLICY_PEDAL,
    POLICY_SPIN,
)
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from planner.owner_clock import OwnerParts, PeriodClock, two_voice_clock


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
    rotation: tuple[int, ...],
) -> list[int]:
    """The per-bar owner part across one carrier-swap block, from the rotation's first part: alternating
    every turn, the second part's turn `bass_led_bars` of the first's, the period halving once from
    *halve_from*. A turn that STRADDLES *halve_from* keeps the old period -- the new one starts at the first
    exchange at or after it, since clamping would sound an early swap, an artefact of the arithmetic.
    `period_pair` is a two-part law: its rotation names exactly two parts."""
    assert len(rotation) == 2, f"period_pair alternates a rotation of two parts, got {list(rotation)}"
    roles: list[int] = []
    bar, remaining, turn_index = start_bar, bars, 0
    while remaining > 0:
        period: int = swap if halve_from is None or bar < halve_from else max(1, swap // 2)
        turn: int = (period if turn_index == 0
                     else bass_led_bars(period=period, ratio=ratio, coprime=coprime))
        chunk: int = min(turn, remaining)
        roles.extend([rotation[turn_index]] * chunk)
        bar += chunk
        remaining -= chunk
        turn_index = 1 - turn_index  # lawcheck: L028 alternation index over a two-part rotation, not a quantity
    return roles


def migrated(*, bar: int, migration: tuple[int, int] | None) -> bool:
    """Whether *bar* lies in the break plan's MIGRATION run `(first bar, bars)` (prelude_break_plan.md
    A2), where the figure sinks into the bass whatever the swap says. The run lifts the "bass turn
    never outruns the soprano's" contract for a migration piece only (operator decision 4: Bach's
    per-piece lower-busier share disperses at X2/df 5.6-8, so a bass-led section is his); it exists
    only on a contract that admits one (`plan_owner_schedule` refuses it elsewhere)."""
    return migration is not None and migration[0] <= bar < migration[0] + migration[1]


def plan_owner_schedule(
    *, blocks: Sequence[tuple[int, int, str]], devices: Mapping[str, DeviceRecipe], contract: str,
    total_bars: int, migration: tuple[int, int] | None, solo_part: int, parts: OwnerParts, seed: int,
    corun: tuple[int, int] | None = None, principal_of: Callable[[int], int] | None = None,
) -> OwnerSchedule:
    """The `period_pair` owner schedule over the device walk's *blocks* -- plan_break's OUTPUT
    blocks, `(start, bars, device)`, contiguous -- as the device ISA realises them, its owners the
    preset's *parts* and the per-piece *solo_part*. Over a REALISED swell panel *corun* `(first bar, bars)` the
    owner the law gives its first bar is HELD, the cause `swell`, the co-owner the formation's principal of it
    (*principal_of*; A3b, output/nvoice_parts/a3b/design.md S2.2)."""
    assert blocks and all(a[0] + a[1] == b[0] for a, b in zip(blocks, blocks[1:])), (
        f"the owner schedule is planned over contiguous body blocks, got {list(blocks)}")
    assert migration is None or admits_migration(contract=contract), (
        f"a migration run {migration} was handed to the owner schedule under the {contract!r} contract, which "
        f"admits no migration (ruled 2026-09-28, prelude_voices.md S9 item 4; nvoice_parts.md S10.6 item 198). "
        f"Drop the run at its producer: the break plan keeps it on `dropped`, never on `events` "
        f"(planner.break_plan.draw_break_plan). A D.solo on the foundation is not a migration and is not "
        f"governed here.")
    clock: PeriodClock = two_voice_clock(devices=devices)
    period: int = inverse_cdf(cdf=clock.periods, u=axis_rng(seed=seed, salt=SEED_AXIS_OWNER_PERIOD_SALT).random())
    bars_of: list[tuple[int, str]] = [
        pair for start, bars, device in blocks
        for pair in _block_owners(recipe=devices[device], start=start, bars=bars, period=period, clock=clock,
                                  contract=contract, total_bars=total_bars, migration=migration,
                                  solo_part=solo_part, parts=parts)]
    bars_of, co_owners = held_corun(bars_of=bars_of, first_bar=blocks[0][0], corun=corun, principal_of=principal_of)
    return of_bars(first_bar=blocks[0][0], owners=[o for o, _c in bars_of], causes=[c for _o, c in bars_of],
                   co_owners=co_owners)


def held_corun(*, bars_of: list[tuple[int, str]], first_bar: int, corun: tuple[int, int] | None,
                principal_of: Callable[[int], int] | None) -> tuple[list[tuple[int, str]], list[int | None]]:
    """*bars_of* with the co-run panel's bars held on its first bar's owner, cause `swell`, and the per-bar co-owners
    (None outside the panel)."""
    if corun is None:
        return bars_of, [None] * len(bars_of)
    lo, hi = corun[0] - first_bar, corun[0] + corun[1] - first_bar
    assert principal_of is not None and 0 <= lo and hi <= len(bars_of), (
        f"the co-run panel {corun} lies outside the body bars {first_bar}..{first_bar + len(bars_of) - 1}, or no "
        f"formation names its co-owner (principal_of)")
    owner: int = bars_of[lo][0]
    held = [(owner, OWNER_CAUSE_SWELL) if lo <= i < hi else pair for i, pair in enumerate(bars_of)]
    return held, [principal_of(owner) if lo <= i < hi else None for i in range(len(bars_of))]


def _block_owners(
    *, recipe: DeviceRecipe, start: int, bars: int, period: int, clock: PeriodClock, contract: str,
    total_bars: int, migration: tuple[int, int] | None, solo_part: int, parts: OwnerParts,
) -> list[tuple[int, str]]:
    """One block's (owner part, cause) per bar, by the device's own vocabulary."""
    assert recipe.policy in (POLICY_SPIN, POLICY_PEDAL), (
        f"device {recipe.name!r} at bar {start} is policy {recipe.policy!r}: only a spin or a pedal "
        f"device owns body bars (a cadence device is the close's)")
    if not is_trade(recipe):
        cause: str = block_cause(recipe)
        owner: int = {OWNER_CAUSE_PEDAL: parts.pedal, OWNER_CAUSE_DEVELOP: parts.develop, OWNER_CAUSE_SOLO: solo_part,
                      OWNER_CAUSE_SPIN: parts.spin}[cause]
        return [(owner, cause)] * bars
    swap: int | None = swap_period(contract=contract, recipe_swap=period)
    cause = OWNER_CAUSE_SPIN if swap is None else OWNER_CAUSE_SWAP_TURN
    roles: list[int] = [parts.rotation[0]] * bars if swap is None else swap_roles(
        bars=bars, swap=swap, start_bar=start, ratio=clock.ratio, coprime=clock.coprime,
        halve_from=press_bar(halves_at=recipe.swap_halves_at, total_bars=total_bars), rotation=parts.rotation)
    return [(parts.migration, OWNER_CAUSE_MIGRATION) if migrated(bar=start + i, migration=migration)
            else (role, cause) for i, role in enumerate(roles)]


def is_trade(recipe: DeviceRecipe) -> bool:
    """Whether a device is a TRADE ground (a swap period): the only device a migration run is realised over."""
    return recipe.swap_period_bars is not None


def block_cause(recipe: DeviceRecipe) -> str:
    """The cause every bar of a NON-trade block carries, by the device's own vocabulary (both tenure laws read it):
    a pedal, a develop rosalia, a D.solo, else a plain spin."""
    assert not is_trade(recipe), f"device {recipe.name!r} is a trade ground: its causes are its tenure law's"
    if recipe.policy == POLICY_PEDAL:
        return OWNER_CAUSE_PEDAL
    if recipe.develop != DEVELOP_STATE:
        return OWNER_CAUSE_DEVELOP
    return OWNER_CAUSE_SOLO if recipe.harmony.op == HARMONY_OP_SOLO else OWNER_CAUSE_SPIN


def migrated_bars(*, blocks: Sequence[tuple[int, int, str]], devices: Mapping[str, DeviceRecipe],
                  migration: tuple[int, int] | None) -> frozenset[int]:
    """The bars the break plan's migration run is REALISED over: its bars inside TRADE blocks only (a run the break
    plan could not place keeps its drawn bars over another device, unrealised, as `_block_owners` reads it)."""
    return frozenset(start + i for start, bars, device in blocks if is_trade(devices[device])
                     for i in range(bars) if migrated(bar=start + i, migration=migration))


def even_split(*, start_bar: int, total: int, turn_bars: int, rotation: tuple[int, ...]) -> tuple[OwnerTurn, ...]:
    """The phase bank's SPIN turns (`even_split`): *total* bars cut into max(2, round(total /
    turn_bars)) contiguous near-equal turns -- the LATER turns take the remainder, so the first swap
    falls as early as the bar count allows -- cycling the *rotation*'s parts by index from its first,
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
        owner: int = rotation[i % len(rotation)]  # lawcheck: L028 alternation index, not a quantity
        turns.append(OwnerTurn(start=bar, bars=bars, owner=owner, cause=OWNER_CAUSE_PHASE))
        bar += bars
    return tuple(turns)
