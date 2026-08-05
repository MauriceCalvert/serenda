"""Device ISA -- a device realises its span through a policy (S4).

Replaces the model's hardcoded ``_realize`` if-ladder with a declarative policy table (A001):
each device binds to ONE policy that decides how its figures tile its span.

  spin  -- the invariant cell (spun_gesture) spun per chord over a descending-fifths grid;
           the device's ``develop`` (state/descend/ascend) and, for a trade, its swap period
           are the only differences. modulate is a spin whose key journey steps a fifth here
           (stamped upstream by the key journey); solo is a spin whose bass is dropped in
           render_body. sequence.down descends (rosalia), sequence.up ASCENDS (the mirror).
  pedal -- the arpeggio figure over a held pedal ``degree`` (figuration_pedal).

The cadence policy (D.close) is realised by the cadence planner, not here (the close is a
CadenceSpec, not a FigurationSpec), so realise_device never sees it. Determinism (A005): a pure
function of the recipe, the drawn cell and the shared fifths cursor.
"""
from __future__ import annotations

from math import gcd

from common.constants_two_voice_texture import (
    PEER_RHYTHM_CYCLE_BARS,
    TWO_VOICE_UPPER_LOWER_RATIO,
)
from common.domain import FigurationSpec, GestureCell
from device_schedule.recipe_types import DeviceRecipe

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
# operator ear 2026-07-15: a monotonic develop rosalia running past this many bars reads as
# monotony ("6 bars descending is too much; alternate material after 3 descending bars"). A develop
# span breaks into <= this-long runs, alternating the develop direction with an in-place rotation
# (state) while the descending-fifths harmony CONTINUES via the shared cursor.
_MAX_DEVELOP_RUN: int = 3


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
) -> list[FigurationSpec]:
    """One device -> its complete, distinct realisation (1+ figuration spans).

    *progression* is this device's own slice of the piece-level root-degree plan, one degree per
    bar. The device SPENDS it; it never derives harmony for itself (that is what the fifths cursor
    did, and it is why every prelude on this path ran one unbroken circle for its whole length).

    *total_bars* is the PIECE's length, and it is here for one reason: the carrier-swap escalation
    is a property of the piece's shape, not of a block's, so the device must be able to place the
    piece's intensification (`press_bar`). It is handed in rather than derived -- a device knows
    only its own span."""
    assert len(progression) == bars, (
        f"device {recipe.name!r} at bar {start_bar} was handed {len(progression)} root degrees for "
        f"{bars} bars. The piece-level plan (planner.harmonic_grammar) must be sliced exactly to "
        f"each device's span -- a short slice means the block tiling and the plan disagree."
    )
    assert total_bars >= bars, (
        f"device {recipe.name!r} spans {bars} bars inside a piece of {total_bars} -- a block "
        f"cannot be longer than its piece. The caller passed the wrong frame."
    )
    policy = _POLICY_REALISE.get(recipe.policy)
    assert policy is not None, (
        f"device {recipe.name!r} has policy {recipe.policy!r}, which realise_device cannot "
        f"realise (realisable policies: {sorted(_POLICY_REALISE)}; a 'cadence' device is the "
        f"cadence planner's job, not the figuration body). Fix the recipe or the tiling."
    )
    return policy(recipe=recipe, start_bar=start_bar, bars=bars, key=key, cell=cell,
                  progression=progression, total_bars=total_bars)


def _spin(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...], total_bars: int,
) -> list[FigurationSpec]:
    """Spin the invariant cell. A trade (swap_period_bars set) hands the figure between the voices
    every swap period, halving that period once at the piece's intensification if the recipe asks;
    a develop rosalia (descend/ascend) breaks its monotonic run at _MAX_DEVELOP_RUN bars, then
    rotates in place while the harmony walks on; a plain state spin runs one carrier for the whole
    span."""
    develop: "str | None" = _SPUN_DEVELOP[recipe.develop]
    family: str = recipe.figure_family or _SPUN   # the device's spin texture (A003), default dialogue
    if recipe.swap_period_bars is not None:
        return _trade_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                            progression=progression, develop=develop,
                            swap=recipe.swap_period_bars, family=family,
                            halve_from=press_bar(recipe=recipe, total_bars=total_bars))
    if develop is None:
        return [_spun_spec(start_bar=start_bar, bars=bars, key=key, cell=cell,
                           progression=progression, role="soprano", develop=None, family=family)]
    return _develop_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                          progression=progression, develop=develop, family=family)


def _trade_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develop: "str | None", swap: int, family: str, halve_from: "int | None" = None,
) -> list[FigurationSpec]:
    """The carrier-swap: hand the figure between the voices every *swap* bars (lead_role
    alternates soprano/bass), so both voices take turns running the cell -- the invention dialogue.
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
    (section 5.24). The asymmetric period is ``swap + _bass_led_bars(swap)``, and the peer's cycle
    is seven; coprime, so the pair recurs every 21 bars instead of every 4."""
    out: list[FigurationSpec] = []
    bar, remaining, role = start_bar, bars, "soprano"
    while remaining > 0:
        period: int = (swap if halve_from is None or bar < halve_from
                       else max(1, swap // 2))
        turn: int = period if role == "soprano" else _bass_led_bars(period=period)
        chunk: int = min(turn, remaining)
        spent: int = bar - start_bar
        out.append(_spun_spec(start_bar=bar, bars=chunk, key=key, cell=cell,
                              progression=progression[spent:spent + chunk],
                              role=role, develop=develop, family=family))
        bar += chunk
        remaining -= chunk
        role = "bass" if role == "soprano" else "soprano"
    return out


def _bass_led_bars(*, period: int) -> int:
    """How many bars the BASS-led turn of a carrier swap runs, against a soprano-led turn of
    *period*: the turn nearest the corpus's own upper : lower busy ratio whose ROLE PERIOD stays
    coprime to the peer's rhythm schedule.

    Two preferences, in this order, and the second is why this is a RANKED choice rather than one
    division. Section 5.18 measured that 100% of this engine's 85 verbatim bar pairs SHARED (planned
    root, led role, bar index mod 4), every distance a multiple of 4, with ZERO residue -- because
    the role period was ``2 * swap`` = 4 and the peer's rhythm cycle was also 4. With this
    asymmetry in place it is 13 of 65 (section 5.24). Periods sharing a
    factor LOCK. So a role period ``period + bass`` coprime to ``PEER_RHYTHM_CYCLE_BARS`` is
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
        key=lambda b: (gcd(period + b, PEER_RHYTHM_CYCLE_BARS) != 1, abs(b - wanted), b),
    )


def _develop_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develop: str, family: str,
) -> list[FigurationSpec]:
    """A develop rosalia with its monotonic run capped (operator ear 2026-07-15). The first
    <=_MAX_DEVELOP_RUN-bar chunk develops (descend/ascend); the next rotates in place (state) while
    the harmony WALKS ON through its own slice; and so on -- so no single direction runs past
    _MAX_DEVELOP_RUN bars. The harmony is continuous across every chunk (the slices abut), so the
    develop chunking never restarts the progression."""
    out: list[FigurationSpec] = []
    bar: int = start_bar
    for i, n in enumerate(_chunk_sizes(bars)):
        mode: "str | None" = develop if i % 2 == 0 else None
        spent: int = bar - start_bar
        out.append(_spun_spec(start_bar=bar, bars=n, key=key, cell=cell,
                              progression=progression[spent:spent + n],
                              role="soprano", develop=mode, family=family))
        bar += n
    return out


def _chunk_sizes(bars: int) -> list[int]:
    """Greedy chunk sizes, each at most _MAX_DEVELOP_RUN, tiling *bars* (6 -> [3, 3], 4 -> [3, 1],
    3 -> [3]) -- so a develop span alternates develop/state in <=3-bar runs."""
    sizes: list[int] = []
    remaining: int = bars
    while remaining > 0:
        n: int = min(_MAX_DEVELOP_RUN, remaining)
        sizes.append(n)
        remaining -= n
    return sizes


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
) -> list[FigurationSpec]:
    """A held pedal: the bass sustains ``harmony.degree`` while the arpeggio figure moves above
    it over the planned progression -- a dominant prolongation, the gather into the close.

    ``total_bars`` is taken for the shared policy contract and not consumed: only the carrier swap
    escalates, and a pedal has no exchange period to halve."""
    degree: int = recipe.harmony.degree if recipe.harmony.degree is not None else 1
    return [FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=_PEDAL_FAMILY,
        lead_role="soprano", pedal_degree=degree)]


_POLICY_REALISE = {"spin": _spin, "pedal": _pedal}
