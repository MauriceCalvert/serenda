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


def realise_device(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...],
) -> list[FigurationSpec]:
    """One device -> its complete, distinct realisation (1+ figuration spans).

    *progression* is this device's own slice of the piece-level root-degree plan, one degree per
    bar. The device SPENDS it; it never derives harmony for itself (that is what the fifths cursor
    did, and it is why every prelude on this path ran one unbroken circle for its whole length)."""
    assert len(progression) == bars, (
        f"device {recipe.name!r} at bar {start_bar} was handed {len(progression)} root degrees for "
        f"{bars} bars. The piece-level plan (planner.harmonic_grammar) must be sliced exactly to "
        f"each device's span -- a short slice means the block tiling and the plan disagree."
    )
    policy = _POLICY_REALISE.get(recipe.policy)
    assert policy is not None, (
        f"device {recipe.name!r} has policy {recipe.policy!r}, which realise_device cannot "
        f"realise (realisable policies: {sorted(_POLICY_REALISE)}; a 'cadence' device is the "
        f"cadence planner's job, not the figuration body). Fix the recipe or the tiling."
    )
    return policy(recipe=recipe, start_bar=start_bar, bars=bars, key=key, cell=cell,
                  progression=progression)


def _spin(
    *, recipe: DeviceRecipe, start_bar: int, bars: int, key: str,
    cell: GestureCell, progression: tuple[int, ...],
) -> list[FigurationSpec]:
    """Spin the invariant cell. A trade (swap_period_bars set) hands the figure between the voices
    every swap period; a develop rosalia (descend/ascend) breaks its monotonic run at
    _MAX_DEVELOP_RUN bars, then rotates in place while the harmony walks on; a plain state spin
    runs one carrier for the whole span."""
    develop: "str | None" = _SPUN_DEVELOP[recipe.develop]
    family: str = recipe.figure_family or _SPUN   # the device's spin texture (A003), default dialogue
    if recipe.swap_period_bars is not None:
        return _trade_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                            progression=progression, develop=develop,
                            swap=recipe.swap_period_bars, family=family)
    if develop is None:
        return [_spun_spec(start_bar=start_bar, bars=bars, key=key, cell=cell,
                           progression=progression, role="soprano", develop=None, family=family)]
    return _develop_specs(start_bar=start_bar, bars=bars, key=key, cell=cell,
                          progression=progression, develop=develop, family=family)


def _trade_specs(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, progression: tuple[int, ...],
    develop: "str | None", swap: int, family: str,
) -> list[FigurationSpec]:
    """The carrier-swap: hand the figure between the voices every *swap* bars (lead_role
    alternates soprano/bass), so both voices take turns running the cell -- the invention dialogue.
    Each sub-span takes its own slice of the device's progression, so the harmony walks straight
    through the swap instead of restarting at it."""
    out: list[FigurationSpec] = []
    bar, remaining, role = start_bar, bars, "soprano"
    while remaining > 0:
        chunk: int = min(swap, remaining)
        spent: int = bar - start_bar
        out.append(_spun_spec(start_bar=bar, bars=chunk, key=key, cell=cell,
                              progression=progression[spent:spent + chunk],
                              role=role, develop=develop, family=family))
        bar += chunk
        remaining -= chunk
        role = "bass" if role == "soprano" else "soprano"
    return out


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
    cell: GestureCell, progression: tuple[int, ...],
) -> list[FigurationSpec]:
    """A held pedal: the bass sustains ``harmony.degree`` while the arpeggio figure moves above
    it over the planned progression -- a dominant prolongation, the gather into the close."""
    degree: int = recipe.harmony.degree if recipe.harmony.degree is not None else 1
    return [FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=_PEDAL_FAMILY,
        lead_role="soprano", pedal_degree=degree)]


_POLICY_REALISE = {"spin": _spin, "pedal": _pedal}
