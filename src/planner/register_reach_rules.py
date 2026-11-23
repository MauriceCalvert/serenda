"""The register ledger's measured reach, available at candidate admission."""

from collections.abc import Iterable, Mapping
from dataclasses import replace
from fractions import Fraction
from itertools import islice

from common.domain_register import RegisterEvent, event_bar
from planner.register_rank_bounds import ReachBounds
from planner.register_script_costs import DPSpan


def seam_type(*, bar: int, events: tuple[RegisterEvent, ...], bar_length: Fraction) -> str:
    return next((event.kind for event in events if event_bar(onset=event.onset, bar_length=bar_length) == bar),
                "continuation")


def reach_admits(*, before: int, after: int, bound: int) -> bool:
    return abs(after - before) <= bound


def bind_reach_edges(*, spans: tuple[DPSpan, ...], events: tuple[RegisterEvent, ...],
                     bar_length: Fraction, bounds: ReachBounds) -> tuple[DPSpan, ...]:
    """Move the ledger's adjacent sounding window condition onto the actual DP transition."""
    def with_edge(previous: DPSpan, current: DPSpan) -> DPSpan:
        bar = current.bars[0]
        if previous.bars[-1] + 1 != bar:
            return current
        kind = seam_type(bar=bar, events=events, bar_length=bar_length)
        inherited = current.edge_admissible

        def admits(before: Mapping[int, int], after: Mapping[int, int]) -> bool:
            return (inherited is None or inherited(before, after)) and all(
                reach_admits(before=before[voice], after=after[voice], bound=bounds[voice][kind])
                for voice in before.keys() & after.keys())

        return replace(current, edge_admissible=admits)

    return spans[:1] + tuple(with_edge(old, new) for old, new in zip(spans, spans[1:]))


def edge_evidence(*, prior: dict, span: DPSpan, arrivals: Iterable[Mapping[int, int]], arrival_count: int) -> str:
    """A bounded account of the seats actually available to a rejected edge."""
    limit = 8
    before = [value[1] for value in islice(prior.values(), limit)]
    after = [{voice: (seat, span.window[voice][seat]) for voice, seat in seats.items()}
             for seats in islice(arrivals, limit)]
    return f"reachable predecessors ({len(prior)}): {before} | admitted arrivals ({arrival_count}): {after}"
