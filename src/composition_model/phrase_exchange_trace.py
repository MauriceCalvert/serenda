"""The phrase-exchange plan in the `.trace` (`docs/Tier3_Design/intrada/_readme.md` S5, S6.4): the slice, the strain
plan and the call, every phrase with its bars, strain, key, roots and carriers, and every departure with its
strength and bars -- the record the operator reads to find where the piece leaves its sources."""
from __future__ import annotations

from composition_model.phrase_exchange_plan import ExchangePlan
from tracer import Tracer


def trace_plan(*, plan: ExchangePlan, slice_name: str, window_bars: int, tracer: Tracer) -> None:
    strains = max(p.strain for p in plan.phrases)
    tracer.trace_decision(f"L2x phrase exchange [{slice_name}] {plan.home}: plan {plan.plan_index + 1}, "
                          f"{strains} strains, call {plan.call}, {len(plan.departures)} departure(s)")
    bar = 1
    for p in plan.phrases:
        bars = p.windows // window_bars
        carriers = "/".join(r.carrier + (f"+{r.third}" if r.third else "") or "-" for r in p.kind.rows)
        mark = f"  <- {p.marked}" if p.marked else ""
        tracer.trace_decision(f"L2x   bars {bar}-{bar + bars - 1} strain {p.strain} {p.kind.name} in {p.key}: "
                              f"roots {list(p.degrees)}, carriers {carriers}{mark}")
        bar += bars
    for d in plan.departures:
        tracer.trace_decision(f"L2x departure {d.name} ({d.strength}): {d.what}")
