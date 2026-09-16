"""Device ISA -- a device realises its span through a policy (S4).

Replaces the model's hardcoded ``_realize`` if-ladder with a declarative policy table (A001):
each device binds to ONE policy that decides how its figures tile its span.

  spin  -- the invariant cell (spun_gesture) spun per chord over a descending-fifths grid;
           the device's ``develop`` (state/descend/ascend) and, for a trade, its swap period
           are the only differences. modulate is a spin whose key journey steps a fifth here
           (stamped upstream by the key journey); solo is a spin whose ACCOMPANIMENT is
           dropped in render_body, leaving the figure alone on the register the planner drew
           for it (#0359 -- usually the soprano, a fifth of pieces the bass). sequence.down descends (rosalia), sequence.up ASCENDS (the mirror).
  pedal -- the arpeggio figure over a held pedal ``degree``, routed to the VM's pedal-GATHER span
           (realizer.realize_plan; the figuration_pedal renderer this line named was excised at T10).

The cadence policy (D.close) is realised by the cadence planner, not here (the close is a
CadenceSpec, not a FigurationSpec), so realise_device never sees it. Determinism (A005): a pure
function of the recipe, the drawn cell and the shared fifths cursor.
"""
from __future__ import annotations

from dataclasses import replace
from math import gcd

from common.constants import FIGURATION_LEAD_ROLES
from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE
from common.constants_two_voice_texture import (
    CARRIER_SWAP_COPRIME_BARS,
    TWO_VOICE_UPPER_LOWER_RATIO,
)
from common.domain import FigurationSpec, GestureCell
from device_schedule.device_schedule_contract import spin_family, swap_period
from device_schedule.device_schedule_recipe_types import DeviceRecipe

# The closed sets the recipe loader validates against.
POLICIES: frozenset[str] = frozenset({"spin", "pedal", "cadence"})
HARMONY_OPS: frozenset[str] = frozenset({"sequence", "modulate", "pedal", "solo", "cadence"})
DEVELOP_MODES: frozenset[str] = frozenset({"state", "descend", "ascend"})

# The spin figure family. spun_dialogue tiles the SAME cell as the lead (with the develop rosalia
# and the carrier-swap) but runs a MOVING 8th-note peer counter-line as the second voice -- a real
# two-voice invention texture, not a soloist over a held strong-beat drone (operator ear 2026-07-15:
# "good lead, accompaniment is weak"). The pedal keeps its own held drone (its gather is the point).
_SPUN: str = "spun_dialogue"
_PEDAL_FAMILY: str = "pedal"
# The harmony op of a device whose bass HOLDS a degree (a member of HARMONY_OPS).
_PEDAL_OP: str = "pedal"
# The descending-fifths cycle and its shared cursor are GONE (harmonic_grammar_campaign.md
# step 3). Every spun span of every device-schedule prelude took its roots from
# `_FIFTHS_CYCLE = (1, 4, 7, 3, 6, 2, 5)` walked by one continuous cursor, unbroken across span
# boundaries -- measured at a fifth on 1.000 of this path's barlines, against Bach's 0.187, with a
# mean consecutive-circle run of 10.71 bars against his 1.39. Our AVERAGE chain was twice his
# longest WTC chain. That seven-line function WAS the defect.
#
# Those Bach figures are the RETIRED chord column and both have since moved: the fifth share is
# 0.326 (campaign section 5.11) and the mean chain 1.22 barlines (section 5.22). The diagnosis of
# the deleted mechanism is unaffected -- 1.000 is outside every reading of the corpus -- and the
# numbers are left as the record of what was measured when the cycle was cut.
#
# The body's roots are now planned ONCE for the whole piece by
# `planner.harmonic_grammar.plan_grammar_progression` and SLICED per device -- the same
# plan-once-slice-per-span shape `fortspinnung_layout._wheel_spans` already uses, which is what
# lets the shared mutable cursor go entirely. A device is handed the slice it owns; it never
# derives harmony for itself.
#
# What the cursor bought is not lost: it existed so "successive spans, even in the same key, get
# a different harmonic phase -- no literal repeat", and a grammar walked continuously across the
# whole body gives that by construction rather than by phase arithmetic.
# develop mode -> the FigurationSpec.spun_develop value ("state" rotates in place -> None).
_SPUN_DEVELOP: dict[str, "str | None"] = {"state": None, "descend": "descend", "ascend": "ascend"}
# The `_MAX_DEVELOP_RUN = 3` cap is RETIRED (operator ruling 2026-08-13). It chopped a develop
# rosalia into <=3-bar runs, forcing an in-place `state` bar after every three of travel, on the
# reading that "6 bars descending is too much". The real rule is narrower: Bach never writes three
# consecutive IDENTICAL bars, and a marching rosalia never repeats a bar -- so travel has no length
# at which it is wrong, and the cap forbade the very fortspinnung it was meant to serve. The
# no-3-identical guard now lives where it belongs, in the DEVELOP SCHEDULE draw
# (planner.develop_schedule, state runs capped at two), and a develop span here runs uncapped.


def press_bar(*, recipe: DeviceRecipe, total_bars: int) -> "int | None":
    """The absolute bar at which this device's carrier-swap period HALVES, or None if it does not.

    The escalation is the PIECE's, not the block's: the corpus fixes one exchange period per piece
    and halves it once, at the intensification (opening_dossier two_voice). So the fraction is read
    against the whole piece and a device block simply finds out whether that bar falls inside it --
    a piece whose walk draws two D.trade blocks escalates ONCE, in whichever block holds the bar,
    rather than once per block."""
    if recipe.swap_halves_at is None:
        return None
    return max(1, round(total_bars * recipe.swap_halves_at))


def realise_device(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], total_bars: int,
    develop_plan: "tuple[str, ...] | None" = None, lead_role: str = "soprano",
    contract: str = CONTRACT_SWAP_DIALOGUE,
    migration: "tuple[int, int] | None" = None,
) -> list[FigurationSpec]:
    """One device -> its complete, distinct realisation (1+ figuration spans).

    *progression* is this device's own slice of the piece-level root-degree plan, one degree per
    bar. The device SPENDS it; it never derives harmony for itself (that is what the fifths cursor
    did, and it is why every prelude on this path ran one unbroken circle for its whole length).

    *total_bars* is the PIECE's length, and it is here for one reason: the carrier-swap escalation
    is a property of the piece's shape, not of a block's, so the device must be able to place the
    piece's intensification (`press_bar`). It is handed in rather than derived -- a device knows
    only its own span.

    *develop_plan* is a per-bar develop schedule (`state`/`descend`/`ascend`, one per bar) the
    planner draws for a CARRIER-SWAP ground so its figure varies across the span instead of pinning
    to one mode (planner.develop_schedule; operator ruling 2026-08-13). None -> the device's own
    recipe develop for every bar (the directional devices keep their defining mode; a flat plan is
    byte-identical to the un-planned ground).

    *lead_role* is which register carries the figure across a PLAIN state spin, drawn by the
    planner (A005 -- this module draws nothing). It exists for `D.solo`: the surviving line of an
    unaccompanied passage is the figure's, and which voice that is, is a musical decision the
    corpus states (finding #0359, `SOLO_LOWER_VOICE_PIECE_SHARE`) rather than a literal. Default
    "soprano" keeps every other caller byte-identical. A carrier swap computes its own per-turn
    roles and a develop rosalia is defined soprano-led, so neither accepts an override -- passing
    one is a caller bug, and asserted as such rather than silently dropped."""
    assert len(progression) == bars, (
        f"device {recipe.name!r} at bar {start_bar} was handed {len(progression)} root degrees for "
        f"{bars} bars. The piece-level plan (planner.harmonic_grammar) must be sliced exactly to "
        f"each device's span -- a short slice means the block tiling and the plan disagree."
    )
    assert total_bars >= bars, (
        f"device {recipe.name!r} spans {bars} bars inside a piece of {total_bars} -- a block "
        f"cannot be longer than its piece. The caller passed the wrong frame."
    )
    assert lead_role in FIGURATION_LEAD_ROLES, (
        f"device {recipe.name!r} at bar {start_bar} was handed lead_role {lead_role!r}; "
        f"the roles are {sorted(FIGURATION_LEAD_ROLES)}."
    )
    assert lead_role == "soprano" or (
        recipe.policy == "spin" and recipe.swap_period_bars is None
        and _SPUN_DEVELOP[recipe.develop] is None
    ), (
        f"device {recipe.name!r} was handed lead_role {lead_role!r}, but only a PLAIN state spin "
        f"(policy 'spin', no swap_period_bars, develop 'state') carries the figure on a drawn "
        f"register. This device is policy {recipe.policy!r}, swap "
        f"{recipe.swap_period_bars!r}, develop {recipe.develop!r}: a carrier swap sets its own "
        f"per-turn roles and a develop rosalia is soprano-led by definition, so the override "
        f"would be silently dropped. Draw the role only for the device that reads it (#0359)."
    )
    policy = _POLICY_REALISE.get(recipe.policy)
    assert policy is not None, (
        f"device {recipe.name!r} has policy {recipe.policy!r}, which realise_device cannot "
        f"realise (realisable policies: {sorted(_POLICY_REALISE)}; a 'cadence' device is the "
        f"cadence planner's job, not the figuration body). Fix the recipe or the tiling."
    )
    return policy(recipe=recipe, start_bar=start_bar, bars=bars, key=key, cell=cell,
                  progression=progression, total_bars=total_bars, develop_plan=develop_plan,
                  lead_role=lead_role, contract=contract, migration=migration)


def _spin(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], total_bars: int,
    develop_plan: "tuple[str, ...] | None", lead_role: str = "soprano",
    contract: str = CONTRACT_SWAP_DIALOGUE,
    migration: "tuple[int, int] | None" = None,
) -> list[FigurationSpec]:
    """Spin the invariant cell. A trade (swap_period_bars set) hands the figure between the voices
    every swap period, halving that period once at the piece's intensification if the recipe asks,
    AND develops per the ground's per-bar develop schedule (develop_plan); a develop rosalia
    (descend/ascend) marches the whole span (the cap is retired, 2026-08-13); a plain state spin
    runs one carrier for the whole span."""
    # The device's spin texture (A003) under the piece's two-voice CONTRACT: its recipe's own
    # (default dialogue) on the swap dialogue, the leaping bass on a fixed-division piece
    # (device_schedule_contract, prelude_break_plan.md B1a).
    family: str = spin_family(contract=contract, recipe_family=recipe.figure_family, default=_SPUN)
    if recipe.swap_period_bars is not None:
        modes: tuple[str, ...] = develop_plan if develop_plan is not None else (recipe.develop,) * bars
        assert len(modes) == bars, (
            f"trade develop schedule is {len(modes)} modes for {bars} bars at {start_bar}")
        develops: tuple["str | None", ...] = tuple(_SPUN_DEVELOP[m] for m in modes)
        # The carrier swap runs on the swap dialogue and is switched off by a fixed-division
        # contract (every bar soprano-led); the develop schedule runs either way.
        swap: "int | None" = swap_period(contract=contract, recipe_swap=recipe.swap_period_bars)
        roles: list[str] = ["soprano"] * bars if swap is None else _swap_roles(
            bars=bars, swap=swap, start_bar=start_bar,
            halve_from=press_bar(recipe=recipe, total_bars=total_bars))
        return _trade_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                            progression=progression, develops=develops,
                            roles=_migrate(roles=roles, start_bar=start_bar, migration=migration),
                            family=family)
    develop: "str | None" = _SPUN_DEVELOP[recipe.develop]
    if develop is None:
        spec: FigurationSpec = _spun_spec(
            start_bar=start_bar, bars=bars, key=key, cell=cell, progression=progression,
            role=lead_role, develop=None, family=family)
        # A state spin over a HELD pedal (`D.pedal.tonic`, the pedal-prelude opening, B1b) carries
        # the degree its bass holds, as the VM pedal's spec does; every other state spin keeps the
        # spec default.
        return [replace(spec, pedal_degree=recipe.harmony.degree)
                if recipe.harmony.op == _PEDAL_OP else spec]
    return _develop_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                          progression=progression, develop=develop, family=family)


def _swap_roles(
    *, bars: int, swap: int, start_bar: int, halve_from: "int | None",
) -> list[str]:
    """The per-bar LEAD ROLE across a carrier swap -- 'soprano'/'bass', alternating every turn, the
    period halving once from *halve_from*, the bass turn asymmetric (`_bass_led_bars`). This is the
    swap schedule ALONE; the develop schedule is orthogonal (which voice carries vs how the figure
    moves) and coalesced against it in `_trade_specs`."""
    roles: list[str] = []
    bar, remaining, role = start_bar, bars, "soprano"
    while remaining > 0:
        period: int = (swap if halve_from is None or bar < halve_from
                       else max(1, swap // 2))
        turn: int = period if role == "soprano" else _bass_led_bars(period=period)
        chunk: int = min(turn, remaining)
        roles.extend([role] * chunk)
        bar += chunk
        remaining -= chunk
        role = "bass" if role == "soprano" else "soprano"
    return roles


def _migrate(*, roles: list[str], start_bar: int, migration: "tuple[int, int] | None") -> list[str]:
    """The break plan's MIGRATION (prelude_break_plan.md A2): over its run -- `(first bar, bars)`,
    the mined crest window -- the figure sinks into the BASS whatever the swap schedule says, and
    comes back after. This is where the "bass turn never outruns the soprano's" contract of
    `_bass_led_bars` is lifted, for a migration piece only (operator decision 4, its condition met by
    the mine: Bach's per-piece lower-busier share disperses at X2/df 5.6-8, so a bass-led section
    is his, not the pooled ratio's). Off a migration (None) the roles are byte-identical."""
    if migration is None:
        return roles
    first, run = migration
    return ["bass" if first <= start_bar + i < first + run else role for i, role in enumerate(roles)]


def _trade_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develops: tuple["str | None", ...], roles: list[str], family: str,
) -> list[FigurationSpec]:
    """The carrier-swap: hand the figure between the voices per *roles* -- one lead role per bar,
    `_swap_roles`' alternation for a swap dialogue, all soprano under a fixed-division contract --
    so both voices take turns running the cell (the invention dialogue) where the contract swaps,
    AND develop per the ground's per-bar schedule *develops* (state/descend/ascend). A spec is
    emitted per maximal run of constant (role, develop): the swap says WHICH voice, the develop
    schedule says HOW it moves, and they change on their own boundaries. With a FLAT develop
    schedule (every bar the same mode -- e.g. the un-planned ground, or any caller not passing a
    plan) the (role, develop) runs are exactly the per-role swap chunks, byte for byte.
    Each sub-span takes its own slice of the device's progression, so the harmony walks straight
    through the swap instead of restarting at it.

    From *halve_from* on, the period HALVES -- the corpus's one structural escalation, and on this
    engine the only thing that ever happened to a long trade block: a 33-bar ground device at a
    fixed two-bar period is seventeen identical exchanges, a metronomic relay. The dossier is
    explicit that the period is the piece's structural clock and that halving it is "the standard,
    and often the only, structural escalation, applied exactly where the sequence needs driving".

    A chunk that STRADDLES the boundary keeps the old period: the new one begins at the first
    exchange that starts at or after *halve_from*. Clamping the chunk to land exactly on the bar
    would emit a short chunk at the old period first, which sounds like an early swap -- an
    artefact of the arithmetic rather than the escalation.

    **The exchange is ASYMMETRIC, and that is a corpus fact** (campaign section 5.17, 2026-08-05).
    In 60.6% of Bach's two-voice clavier bars the UPPER voice is the busier and in only 26.7% the
    lower -- a ratio of 2.27 : 1 -- while this engine ran 1.45 : 1, because a swap that hands the
    figure over in EQUAL turns cannot produce an unequal texture whatever else is changed. The
    soprano-led turn therefore takes the mined period and the bass-led turn takes
    ``_bass_led_bars`` of it. Nothing else about the exchange moves: the period is still the mined
    one, the escalation still halves it once, and the harmony still walks straight through.

    It also breaks the four-bar LOCK-STEP (section 5.18). The role period was ``2 * swap`` -- 4 for
    the mined swap of 2 -- and the peer's rhythm cycle was also 4, so the (peer rhythm, led role)
    pair recurred exceptionlessly and 100% of this engine's 85 verbatim bar pairs shared
    (root, led role, bar index mod 4) with every distance a multiple of 4 and ZERO residue.
    Measured after the change: 13 of 65, so the coincidence survives only as a coincidence
    (section 5.24). The asymmetric period is ``swap + _bass_led_bars(swap)``, chosen coprime to
    the ``CARRIER_SWAP_COPRIME_BARS`` seed (7), so the pair no longer recurs in phase. (The seed
    was the peer's shape-cycle length until the peer rhythm became a per-bar draw with no cycle,
    peer_rhythm_grammar.md; it survives as the coprimality seed alone.)"""
    assert len(develops) == bars and len(roles) == bars, (
        f"trade schedule is {len(develops)} develops / {len(roles)} roles for {bars} bars at "
        f"{start_bar}")
    out: list[FigurationSpec] = []
    b: int = 0
    while b < bars:
        role, dev = roles[b], develops[b]
        run: int = 1
        while b + run < bars and roles[b + run] == role and develops[b + run] == dev:
            run += 1
        out.append(_spun_spec(start_bar=start_bar + b, bars=run, key=key, cell=cell,
                              progression=progression[b:b + run],
                              role=role, develop=dev, family=family))
        b += run
    return out


def _bass_led_bars(*, period: int) -> int:
    """How many bars the BASS-led turn of a carrier swap runs, against a soprano-led turn of
    *period*: the turn nearest the corpus's own upper : lower busy ratio whose ROLE PERIOD stays
    coprime to the carrier-swap coprimality seed (``CARRIER_SWAP_COPRIME_BARS``).

    Two preferences, in this order, and the second is why this is a RANKED choice rather than one
    division. Section 5.18 measured that 100% of this engine's 85 verbatim bar pairs SHARED (planned
    root, led role, bar index mod 4), every distance a multiple of 4, with ZERO residue -- because
    the role period was ``2 * swap`` = 4 and the peer's rhythm cycle was also 4. With this
    asymmetry in place it is 13 of 65 (section 5.24). Periods sharing a
    factor LOCK. So a role period ``period + bass`` coprime to ``CARRIER_SWAP_COPRIME_BARS`` is
    preferred over one that is not, and the corpus ratio then picks among the survivors: a mined
    swap of 2 gives a bass turn of 1 and a role period of 3, a swap of 4 gives 1 and 5.

    It RANKS rather than gates, because a gate here can empty. At the carrier-swap escalation the
    period halves to 1, and a one-bar soprano turn admits only a one-bar bass turn -- role period
    2, which shares a factor with 4 and cannot be avoided at any bass turn. A hard filter would
    have to abort a compose over it. The lock is broken there by the interlock draw instead: the
    peer's rhythm is no longer a pure function of the bar index once a per-piece drawn set of bars
    takes the figure's own onsets, so two bars four apart differ whenever exactly one is drawn.

    Never zero, and never longer than the soprano turn: a swap that never hands the figure over is
    not a swap -- the trade device's whole signature, recoverable from the notes by the round-trip
    gate, is that both voices take turns -- and a bass turn that outran the soprano's would invert
    the very ratio this exists to state."""
    wanted: float = period / TWO_VOICE_UPPER_LOWER_RATIO
    return min(
        range(1, period + 1),
        key=lambda b: (gcd(period + b, CARRIER_SWAP_COPRIME_BARS) != 1, abs(b - wanted), b),
    )


def _develop_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develop: str, family: str,
) -> list[FigurationSpec]:
    """A develop rosalia over the WHOLE span -- one spec, the figure marching (descend/ascend)
    every bar. The retired `_MAX_DEVELOP_RUN` cap chopped this into <=3-bar develop/state runs
    (operator ruling 2026-08-13: travel is unrestricted, a marching line has no length at which it
    is wrong). The harmony walks through it via the progression slice, one degree per bar, and the
    rosalia re-seats to the chord every barline (spun_rosalia), so nothing runs off the frame."""
    return [_spun_spec(start_bar=start_bar, bars=bars, key=key, cell=cell,
                       progression=progression, role="soprano", develop=develop, family=family)]


def _spun_spec(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    role: str, develop: "str | None", family: str = _SPUN,
) -> FigurationSpec:
    assert len(progression) == bars, (
        f"spun span at bar {start_bar} got {len(progression)} degrees for {bars} bars")
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=family,
        lead_role=role, spun_cell=cell, spun_develop=develop, elaborate=True)


def _pedal(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], total_bars: int,
    develop_plan: "tuple[str, ...] | None" = None, lead_role: str = "soprano",
    contract: str = CONTRACT_SWAP_DIALOGUE,
    migration: "tuple[int, int] | None" = None,
) -> list[FigurationSpec]:
    """A held pedal: the bass sustains ``harmony.degree`` while the arpeggio figure moves above
    it over the planned progression -- a dominant prolongation, the gather into the close.

    ``total_bars`` is taken for the shared policy contract and not consumed: only the carrier swap
    escalates, and a pedal has no exchange period to halve. ``develop_plan`` is likewise for the
    shared policy contract -- a pedal's figure is the arpeggio, not the spun cell, so it has no
    develop mode to schedule. ``lead_role`` the same: the pedal's registers are its own (the bass
    holds the degree, the arpeggio moves above it), so `realise_device` refuses a non-default one
    here rather than letting it look effective."""
    degree: int = recipe.harmony.degree if recipe.harmony.degree is not None else 1
    return [FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=_PEDAL_FAMILY,
        lead_role="soprano", pedal_degree=degree)]


_POLICY_REALISE = {"spin": _spin, "pedal": _pedal}
