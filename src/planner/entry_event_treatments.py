"""Each rotating entry's TREATMENT, stated before any lead is drawn (T1d.2a: output/nvoice_parts/t1/design.md S18).

`entry_planner_spans` chooses a development or peroration entry's device with `treatment_for` -- from the cause's
STATION, the exhibition LEDGER and whether the entry covers a structural arrival, never from its lead -- and marks the
ledger after each entry. This module replays exactly that walk (the development causes in order, then the
peroration), so the lead law can know which events are strettos BEFORE it chooses their leads: the woven Form
realises a stretto on the formation's one geometry (`weave.weave_stretto.stretto_parts`: the foundation leads), so a
`rotation` plan fixes that lead at source rather than naming a part the weave would not sound first.
"""
from common.domain import CadenceSpec, DevelopmentPlan, ExhibitionLedger
from planner.entry_planner_spans import _on_structural_arrival, _recap_bar
from planner.entry_planner_treatment import treatment_for


def event_treatments(*, development: DevelopmentPlan, ledger: ExhibitionLedger, cadences: list[CadenceSpec],
                     key_journey: list[tuple[int, str]], entry_bars: int, recap_bar: int | None = None) -> tuple[str, ...]:
    """The treatment of every rotating event -- each development cause, then the peroration -- in that order."""
    cadence_bars: set[int] = {bar for c in cadences for bar in range(c.bar - c.bars + 1, c.bar + 1)}
    out: list[str] = []
    for cause in development.causes:
        treatment, combination = treatment_for(
            span="development", cause=cause.cause, ledger=ledger, station=development.station_for(cause),
            on_structural_arrival=_on_structural_arrival(
                bar=cause.bar, entry_bars=entry_bars, key_journey=key_journey, cadence_bars=cadence_bars))
        out.append(treatment)
        ledger = ledger if combination is None else ledger.mark(ordinal=combination.ordinal)
    pero_bar: int = recap_bar if recap_bar is not None else _recap_bar(cadences=cadences, key_journey=key_journey, entry_bars=entry_bars)
    treatment, _combination = treatment_for(
        span="peroration", cause="peroration", ledger=ledger, station="peroration",
        on_structural_arrival=_on_structural_arrival(
            bar=pero_bar, entry_bars=entry_bars, key_journey=key_journey, cadence_bars=cadence_bars))
    out.append(treatment)
    return tuple(out)
