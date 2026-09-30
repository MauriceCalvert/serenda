"""The figuration span TILER -- planning work, in the planner (T4).

Lifted out of `composition_model/figuration.py`, where it was planning code inside a Form
model and imported cross-model by `periodic.py` (`vm_migration.md` S8 item 4). Tiling the
body into spans is a PLANNER decision -- which bars carry figuration and where the key changes
split them -- and nothing here renders a note.

The move also cuts the last edge from the dance path into `composition_model/figuration.py`,
so `PeriodicModel` no longer imports the Form that T10 deletes.

The periodic dance is its only caller. Every span still stamps `lead_voice=0` (the FigurationSpec
field is required until the parts core's K12), but the gait reads its melody part from the formation
(`gait.gait_parts`, since K11), not from that field. The figuration Form's per-span options died
with that Form and were deleted 2026-09-15: the figure TRADE between the hands (#0072; the
prelude's trade is now the device_schedule `D.trade` device), and the whole-body WTC 846 arc
`wtc_arc` (now the `prelude_arch` Form) together with the held-inner-voice cell that was parked
on it.
"""
from __future__ import annotations

from common.constants import DESCENDING_FIFTHS_DEGREE_CYCLE
from common.domain import CadenceSpec, FigurationSpec
from planner.key_planner import key_at_bar
from planner.progression_planner import plan_figuration_progression


def _span(
    start_bar: int, bars: int, from_key: str,
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
) -> FigurationSpec:
    """One figuration span carrying its model-supplied through-composed progression: the
    per-span circle sized to the span (progression_planner.plan_figuration_progression),
    walking *cycle* -- the descending circle of fifths by default, a SEED-DRAWN cycle when the
    model draws one (seed_must_vary_everything), so two seeds differ in harmony."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=0,
        progression=plan_figuration_progression(span_bars=bars, cycle=cycle),
    )


def figuration_spans(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    total_bars: int,
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
) -> list[FigurationSpec]:
    """The figuration body: maximal runs of non-cadence bars, split at
    key-journey boundaries so each span sounds in ONE local key
    (prelude_probe.md S4.3, design doc retired at 6d27e2b8). Covers every non-cadence bar from bar 1; the
    cadence stamps own the rest. Each span carries its own through-composed
    progression (see _span)."""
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

    return [
        _span(start_bar=s, bars=b, from_key=k, cycle=cycle)
        for s, b, k in placements
    ]
