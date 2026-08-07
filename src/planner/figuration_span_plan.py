"""The figuration span TILER -- planning work, in the planner (T4).

Lifted out of `composition_model/figuration.py`, where it was planning code inside a Form
model and imported cross-model by `periodic.py` (`vm_migration.md` S8 item 4). Tiling the
body into spans is a PLANNER decision -- which bars carry figuration, where the key changes
split them, which register leads each -- and nothing here renders a note.

The move also cuts the last edge from the dance path into `composition_model/figuration.py`,
so `PeriodicModel` no longer imports the Form that T10 deletes.
"""
from __future__ import annotations

from common.constants import DESCENDING_FIFTHS_DEGREE_CYCLE
from common.domain import CadenceSpec, FigurationSpec
from planner.key_planner import key_at_bar
from planner.progression_planner import plan_figuration_progression, plan_prelude_arc

# A span must be at least this many bars to host a figure trade (finding
# #0072): a running passage that passes to the other hand needs room, so a
# one-bar span inherits the prior register role rather than flipping for a
# single bar. Module-private (only the figuration model's lead-role planner
# reads it), so it lives here at minimal scope.
_MIN_TRADE_SPAN_BARS: int = 2


def _span(
    start_bar: int, bars: int, from_key: str, lead_role: str,
    harmonic_shape: str = "cycle",
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
) -> FigurationSpec:
    """One figuration span carrying its model-supplied through-composed
    progression. *harmonic_shape* selects it: "cycle" (default) is the per-span
    circle sized to the span (progression_planner.plan_figuration_progression),
    walking *cycle* -- the descending circle of fifths by default, a SEED-DRAWN
    cycle when the model draws one (seed_must_vary_everything), so two seeds differ
    in harmony; "wtc_arc" is the whole-body 846 arc (plan_prelude_arc, cycle-agnostic)
    -- used when the WTC prelude runs the whole body as ONE home-key span.
    *lead_role* selects which register runs the figure this span (finding #0072):
    "soprano" (the default, figure high over a slow line below) or "bass" (figure low
    under a slow line above). The voice INDEX each maps to is owned by the renderer
    (voice 0 stays above voice 1)."""
    progression: tuple[int, ...] = (
        plan_prelude_arc(span_bars=bars) if harmonic_shape == "wtc_arc"
        else plan_figuration_progression(span_bars=bars, cycle=cycle)
    )
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=0,
        progression=progression, lead_role=lead_role,
        # 846 held inner voice PARKED: it needs the voice-layout unify (#0156) to render
        # (the 3-voice bass-rhythm guard stalls on the held fill until then). Re-enable by
        # setting this to (harmonic_shape == "wtc_arc") + wtc_prelude voice_count 3.
        held_inner=False,
    )


def _assign_lead_roles(
    spans: list[tuple[int, int, str]], figure_trading: bool,
) -> list[str]:
    """The per-span register lead role (finding #0072). With trading OFF every
    span leads from the soprano (byte-identical to the pre-trade engine). With
    trading ON the figure TRADES between the hands across spans: the prelude
    opens in the bright soprano register and the lead flips at each span that is
    long enough to host a real running passage (a trade needs room -- a one-bar
    span inherits the prior role rather than flipping for a single bar, so the
    placement follows the span BUDGET, not a blind per-index toggle, D005).

    *spans* is the (start_bar, bars, key) list in playing order."""
    if not figure_trading:
        return ["soprano"] * len(spans)
    roles: list[str] = []
    current: str = "soprano"  # the prelude opens bright (the historical register)
    for i, (_start, bars, _key) in enumerate(spans):
        if i == 0:
            roles.append(current)
            continue
        # A span long enough to carry a running figure flips the lead; a
        # too-short span (no room for a trade) holds the previous role.
        if bars >= _MIN_TRADE_SPAN_BARS:
            current = "bass" if current == "soprano" else "soprano"
        roles.append(current)
    return roles


def figuration_spans(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    total_bars: int,
    figure_trading: bool = False,
    harmonic_shape: str = "cycle",
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
) -> list[FigurationSpec]:
    """The figuration body: maximal runs of non-cadence bars, split at
    key-journey boundaries so each span sounds in ONE local key
    (prelude_probe.md S4.3). Covers every non-cadence bar from bar 1; the
    cadence stamps own the rest. *figure_trading* defaults False (no trade) so
    the shared callers -- the periodic gait model reuses this span-splitter -- stay
    byte-identical; only the prelude opts in. Each span carries its own
    through-composed
    progression (see _span) and its register lead role (see _assign_lead_roles,
    finding #0072)."""
    cadence_bars: set[int] = set()
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            cadence_bars.add(b)

    placements: list[tuple[int, int, str]] = []
    start: int | None = None
    span_key: str | None = None
    for bar in range(1, total_bars + 1):
        if bar in cadence_bars:
            if start is not None:
                placements.append((start, bar - start, span_key))
                start = None
            continue
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if start is None:
            start, span_key = bar, key
        elif key != span_key:
            placements.append((start, bar - start, span_key))
            start, span_key = bar, key
    if start is not None:
        placements.append((start, total_bars + 1 - start, span_key))

    lead_roles: list[str] = _assign_lead_roles(
        spans=placements, figure_trading=figure_trading,
    )
    return [
        _span(start_bar=s, bars=b, from_key=k, lead_role=role,
              harmonic_shape=harmonic_shape, cycle=cycle)
        for (s, b, k), role in zip(placements, lead_roles)
    ]
