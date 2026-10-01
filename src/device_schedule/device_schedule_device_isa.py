"""Device ISA -- a device realises its span through a policy (S4).

Replaces the model's hardcoded ``_realize`` if-ladder with a declarative policy table (A001):
each device binds to ONE policy that decides how its figures tile its span.

  spin  -- the invariant cell (spun_gesture) spun per chord over a descending-fifths grid;
           the device's ``develop`` (state/descend/ascend) and, for a trade, its carrier swap
           are the only differences. modulate is a spin whose key journey steps a fifth here
           (stamped upstream by the key journey); solo is a spin whose ACCOMPANIMENT is
           tacet -- seated T by the texture plan and never rendered (realizer.realize_spun_delegate,
           S1.4 B1) -- leaving the figure alone on the register the planner drew for it (#0359 --
           usually the soprano, a fifth of pieces the bass). sequence.down descends (rosalia),
           sequence.up ASCENDS (the mirror).
  pedal -- the arpeggio figure over a held pedal ``degree``, routed to the VM's pedal-GATHER span
           (realizer.realize_plan; the figuration_pedal renderer this line named was excised at T10).

WHICH register carries the figure in each bar is not decided here: the planner's owner schedule
(planner.device_schedule_owner, prelude_voices.md S4.4) hands every device its per-bar owners, and
the ISA cuts one span per (owner, develop) run. The cadence policy (D.close) is realised by the
cadence planner, not here (the close is a CadenceSpec, not a FigurationSpec), so realise_device
never sees it. Determinism (A005): a pure function of the recipe, the drawn cell, the root slice
and the owners.
"""
from __future__ import annotations

from common.constants import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_PEDAL,
)
from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE
from common.domain import FigurationSpec, GestureCell
from device_schedule.device_schedule_contract import spin_family
from device_schedule.device_schedule_recipe_types import DeviceRecipe

# The closed sets the recipe loader validates against. The members the owner planner reads
# (planner.device_schedule_owner) are named, so the vocabulary has one spelling.
POLICY_SPIN: str = "spin"
POLICY_PEDAL: str = "pedal"
HARMONY_OP_SOLO: str = "solo"
HARMONY_OP_PEDAL: str = "pedal"
DEVELOP_STATE: str = "state"
POLICIES: frozenset[str] = frozenset({POLICY_SPIN, POLICY_PEDAL, "cadence"})
HARMONY_OPS: frozenset[str] = frozenset({"sequence", "modulate", HARMONY_OP_PEDAL, HARMONY_OP_SOLO, "cadence"})
DEVELOP_MODES: frozenset[str] = frozenset({DEVELOP_STATE, "descend", "ascend"})

# The spin figure family. spun_dialogue tiles the SAME cell as the lead (with the develop rosalia
# and the carrier-swap) but runs a MOVING 8th-note peer counter-line as the second voice -- a real
# two-voice invention texture, not a soloist over a held strong-beat drone (operator ear 2026-07-15:
# "good lead, accompaniment is weak"). The pedal keeps its own held drone (its gather is the point).
_SPUN: str = FIGURE_FAMILY_DIALOGUE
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
# The body's roots are now planned ONCE for the whole piece by the phrased grammar walk
# (`composition_model.device_schedule_sounding_roots.plan_body_roots` -> `planner.phrase_plan.
# plan_phrased_body`, against the roots later passes fix, #0527) and SLICED per device -- the same
# plan-once-slice-per-span shape `fortspinnung_layout._wheel_spans` already uses, which is what
# lets the shared mutable cursor go entirely. A device is handed the slice it owns; it never
# derives harmony for itself.
#
# What the cursor bought is not lost: it existed so "successive spans, even in the same key, get
# a different harmonic phase -- no literal repeat", and a grammar walked continuously across the
# whole body gives that by construction rather than by phase arithmetic.
# develop mode -> the FigurationSpec.spun_develop value ("state" rotates in place -> None).
_SPUN_DEVELOP: dict[str, "str | None"] = {DEVELOP_STATE: None, "descend": "descend", "ascend": "ascend"}
# The `_MAX_DEVELOP_RUN = 3` cap is RETIRED (operator ruling 2026-08-13). It chopped a develop
# rosalia into <=3-bar runs, forcing an in-place `state` bar after every three of travel, on the
# reading that "6 bars descending is too much". The real rule is narrower: Bach never writes three
# consecutive IDENTICAL bars, and a marching rosalia never repeats a bar -- so travel has no length
# at which it is wrong, and the cap forbade the very fortspinnung it was meant to serve. The
# no-3-identical guard now lives where it belongs, in the DEVELOP SCHEDULE draw
# (planner.develop_schedule, state runs capped at two), and a develop span here runs uncapped.


def realise_device(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], owners: tuple[int, ...], foundation: int,
    develop_plan: "tuple[str, ...] | None" = None,
    contract: str = CONTRACT_SWAP_DIALOGUE,
) -> list[FigurationSpec]:
    """One device -> its complete, distinct realisation (1+ figuration spans).

    *progression* is this device's own slice of the piece-level root-degree plan, one degree per
    bar. The device SPENDS it; it never derives harmony for itself (that is what the fifths cursor
    did, and it is why every prelude on this path ran one unbroken circle for its whole length).

    *owners* is this device's slice of the planner's owner schedule, one owner PART per bar
    (planner.device_schedule_owner, nvoice_parts.md S4.1): which part carries the figure. A trade's
    owners alternate by turn; every other device runs ONE carrier for its span, and a pedal's is never
    *foundation*, the part that holds the pedal -- a slice that says otherwise is a planner bug,
    refused here rather than silently dropped.

    *develop_plan* is a per-bar develop schedule (`state`/`descend`/`ascend`, one per bar) the
    planner draws for a CARRIER-SWAP ground so its figure varies across the span instead of pinning
    to one mode (planner.develop_schedule; operator ruling 2026-08-13). None -> the device's own
    recipe develop for every bar (the directional devices keep their defining mode; a flat plan is
    byte-identical to the un-planned ground)."""
    assert len(progression) == bars, (
        f"device {recipe.name!r} at bar {start_bar} was handed {len(progression)} root degrees for "
        f"{bars} bars. The piece-level plan (planner.harmonic_grammar) must be sliced exactly to "
        f"each device's span -- a short slice means the block tiling and the plan disagree."
    )
    assert len(owners) == bars, (
        f"device {recipe.name!r} at bar {start_bar} ({bars} bars) was handed {len(owners)} owners "
        f"{owners}: the owner schedule gives exactly one owner per bar of the device."
    )
    assert all(type(o) is int and o >= 0 for o in owners), (
        f"device {recipe.name!r} at bar {start_bar} was handed owners {owners}: an owner is a part index "
        f"(the formation's part order), never a role name."
    )
    policy = _POLICY_REALISE.get(recipe.policy)
    assert policy is not None, (
        f"device {recipe.name!r} has policy {recipe.policy!r}, which realise_device cannot "
        f"realise (realisable policies: {sorted(_POLICY_REALISE)}; a 'cadence' device is the "
        f"cadence planner's job, not the figuration body). Fix the recipe or the tiling."
    )
    return policy(recipe=recipe, start_bar=start_bar, bars=bars, key=key, cell=cell,
                  progression=progression, owners=owners, foundation=foundation, develop_plan=develop_plan,
                  contract=contract)


def device_family(*, recipe: DeviceRecipe, contract: str) -> str:
    """The figure family every span of a *recipe* device wears under *contract*: the held pedal for a
    pedal device, else its spin texture (`spin_family`). A pure function of the recipe, so the body
    planner reads it before any span exists -- the seam pivot fires by the outgoing bar's family, and the
    walk must know where it will (#0527)."""
    return FIGURE_FAMILY_PEDAL if recipe.policy == POLICY_PEDAL else spin_family(
        contract=contract, recipe_family=recipe.figure_family, default=_SPUN)


def _spin(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], owners: tuple[int, ...], foundation: int,
    develop_plan: "tuple[str, ...] | None", contract: str = CONTRACT_SWAP_DIALOGUE,
) -> list[FigurationSpec]:
    """Spin the invariant cell. A trade (swap_period_bars set) runs the owners it is handed -- the
    planner's carrier swap, halved at the piece's intensification, migrated -- AND develops per the
    ground's per-bar develop schedule (develop_plan); a develop rosalia (descend/ascend) marches the
    whole span on its one part (the cap is retired, 2026-08-13); a plain state spin runs its one
    carrier (the preset's spin part, or a D.solo's drawn part) for the whole span. *foundation* is
    the pedal's, taken for the shared policy contract and not consumed."""
    # The device's spin texture (A003) under the piece's two-voice CONTRACT: its recipe's own
    # (default dialogue) on the swap dialogue, the leaping bass on a fixed-division piece
    # (device_schedule_contract, prelude_break_plan.md B1a). Whether the swap runs is the owner
    # schedule's (the contract zeroes it there).
    family: str = device_family(recipe=recipe, contract=contract)
    if recipe.swap_period_bars is not None:
        modes: tuple[str, ...] = develop_plan if develop_plan is not None else (recipe.develop,) * bars
        assert len(modes) == bars, (
            f"trade develop schedule is {len(modes)} modes for {bars} bars at {start_bar}")
        develops: tuple["str | None", ...] = tuple(_SPUN_DEVELOP[m] for m in modes)
        return _trade_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                            progression=progression, develops=develops, parts=list(owners),
                            family=family)
    assert len(set(owners)) == 1, (
        f"device {recipe.name!r} at bar {start_bar} is not a trade, so it runs ONE carrier for its "
        f"span; the owner schedule handed it {owners}")
    develop: "str | None" = _SPUN_DEVELOP[recipe.develop]
    if develop is None:
        return [_spun_spec(start_bar=start_bar, bars=bars, key=key, cell=cell,
                           progression=progression, part=owners[0], develop=None, family=family)]
    # A develop rosalia runs on the part the texture preset's `develop` selector names (nvoice_parts.md S4.1,
    # K2): the plan decides, the device reads.
    return _develop_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                          progression=progression, develop=develop, family=family, part=owners[0])


def _trade_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develops: tuple["str | None", ...], parts: list[int], family: str,
) -> list[FigurationSpec]:
    """The carrier-swap: hand the figure between the parts per *parts* -- one owner part per bar,
    the owner schedule's (planner.device_schedule_owner): the swap's alternation on a swap dialogue,
    the rotation's first part under a fixed-division contract (which admits no migration), the migration
    part over a migration run on a contract that admits one --
    so both voices take turns running the cell (the invention dialogue) where the contract swaps,
    AND develop per the ground's per-bar schedule *develops* (state/descend/ascend). A spec is
    emitted per maximal run of constant (part, develop): the swap says WHICH part, the develop
    schedule says HOW it moves, and they change on their own boundaries. With a FLAT develop
    schedule (every bar the same mode -- e.g. the un-planned ground, or any caller not passing a
    plan) the (part, develop) runs are exactly the per-part swap chunks, byte for byte.
    Each sub-span takes its own slice of the device's progression, so the harmony walks straight
    through the swap instead of restarting at it.

    From *halve_from* on, the period HALVES -- the corpus's one structural escalation, and on this
    engine the only thing that ever happened to a long trade block: a 33-bar ground device at a
    fixed two-bar period is seventeen identical exchanges, a metronomic relay (the arithmetic is
    the owner planner's, `swap_roles` and `bass_led_bars`). The dossier is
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
    ``bass_led_bars`` of it. Nothing else about the exchange moves: the period is still the mined
    one, the escalation still halves it once, and the harmony still walks straight through.

    It also breaks the four-bar LOCK-STEP (section 5.18). The role period was ``2 * swap`` -- 4 for
    the mined swap of 2 -- and the peer's rhythm cycle was also 4, so the (peer rhythm, led role)
    pair recurred exceptionlessly and 100% of this engine's 85 verbatim bar pairs shared
    (root, led role, bar index mod 4) with every distance a multiple of 4 and ZERO residue.
    Measured after the change: 13 of 65, so the coincidence survives only as a coincidence
    (section 5.24). The asymmetric period is ``swap + bass_led_bars(swap)``, chosen coprime to
    the ``CARRIER_SWAP_COPRIME_BARS`` seed (7), so the pair no longer recurs in phase. (The seed
    was the peer's shape-cycle length until the peer rhythm became a per-bar draw with no cycle,
    peer_rhythm_grammar.md; it survives as the coprimality seed alone.)"""
    assert len(develops) == bars and len(parts) == bars, (
        f"trade schedule is {len(develops)} develops / {len(parts)} parts for {bars} bars at "
        f"{start_bar}")
    out: list[FigurationSpec] = []
    b: int = 0
    while b < bars:
        part, dev = parts[b], develops[b]
        run: int = 1
        while b + run < bars and parts[b + run] == part and develops[b + run] == dev:
            run += 1
        out.append(_spun_spec(start_bar=start_bar + b, bars=run, key=key, cell=cell,
                              progression=progression[b:b + run],
                              part=part, develop=dev, family=family))
        b += run
    return out


def _develop_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develop: str, family: str, part: int,
) -> list[FigurationSpec]:
    """A develop rosalia over the WHOLE span -- one spec, the figure marching (descend/ascend)
    every bar. The retired `_MAX_DEVELOP_RUN` cap chopped this into <=3-bar develop/state runs
    (operator ruling 2026-08-13: travel is unrestricted, a marching line has no length at which it
    is wrong). The harmony walks through it via the progression slice, one degree per bar, and the
    rosalia re-seats to the chord every barline (spun_rosalia), so nothing runs off the frame."""
    return [_spun_spec(start_bar=start_bar, bars=bars, key=key, cell=cell,
                       progression=progression, part=part, develop=develop, family=family)]


def _spun_spec(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    part: int, develop: "str | None", family: str = _SPUN,
) -> FigurationSpec:
    assert len(progression) == bars, (
        f"spun span at bar {start_bar} got {len(progression)} degrees for {bars} bars")
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key,
        progression=progression, figure_family=family,
        lead_part=part, spun_cell=cell, spun_develop=develop, elaborate=True)


def _pedal(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], owners: tuple[int, ...], foundation: int,
    develop_plan: "tuple[str, ...] | None" = None,
    contract: str = CONTRACT_SWAP_DIALOGUE,
) -> list[FigurationSpec]:
    """A held pedal: the bass sustains ``harmony.degree`` while the arpeggio figure moves above
    it over the planned progression -- a dominant prolongation, the gather into the close.

    ``develop_plan`` and ``contract`` are taken for the shared policy contract and not consumed:
    a pedal's figure is the arpeggio, not the spun cell, so it has no develop mode and no swap.
    The pedal HOLDS its degree in the *foundation*, so ONE other part runs the arpeggio above it (the
    preset's `pedal` selector names it, the formation's first part), and a slice that says otherwise is
    refused rather than let look effective."""
    assert len(set(owners)) == 1 and owners[0] != foundation, (
        f"pedal {recipe.name!r} at bar {start_bar} holds its degree in the foundation (part {foundation}), so "
        f"one other part runs the arpeggio above it; the owner schedule handed it {owners}")
    assert recipe.harmony.degree is not None, (
        f"pedal {recipe.name!r} at bar {start_bar} states no degree to hold; the recipe loader refuses such a "
        f"pedal (device_schedule_recipe_device_parse), so this recipe was built past it")
    degree: int = recipe.harmony.degree
    return [FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key,
        progression=progression, figure_family=FIGURE_FAMILY_PEDAL,
        lead_part=owners[0], pedal_degree=degree)]


_POLICY_REALISE = {POLICY_SPIN: _spin, POLICY_PEDAL: _pedal}
