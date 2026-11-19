"""Experimental two-bar regrouping on a periodic return over sustained support."""

from fractions import Fraction

from common.domain_figure_plan import FigurePlan
from common.domain_metric_grouping import MetricGrouping, hemiola
from tracer import Tracer

_BAR = Fraction(3, 8)
_QUAVER = Fraction(1, 8)
_SIXTEENTHS = (Fraction(1, 16),) * 6


def _eligible(plan: FigurePlan, bar: int, returns: frozenset[int]) -> bool:
    opening, restatement, continuation = plan.two_tunes[bar:bar + 3]
    return (
        bar in returns and bar + 1 in returns
        and opening is not None and opening.start
        and restatement is not None and restatement.restate is not None
        and (continuation is None or continuation.start)
        and all(plan.cells[b] == _SIXTEENTHS and plan.lower_cells[b] == (_BAR,)
                for b in (bar, bar + 1))
    )


def return_site(*, plan: FigurePlan, spans: tuple[tuple[int, int], ...], returns: frozenset[int]) -> int | None:
    """Latest complete two-bar return topic over held bass, with a bar to resume."""
    sites = [bar for start, count in spans for bar in range(start, start + count - 2)
             if _eligible(plan, bar, returns)]
    return max(sites) if sites else None


def return_feint(*, plan: FigurePlan, spans: tuple[tuple[int, int], ...], returns: frozenset[int],
                 part: int, tracer: Tracer) -> tuple[MetricGrouping, ...]:
    bar = return_site(plan=plan, spans=spans, returns=returns)
    if bar is None:
        return ()
    start = bar * _BAR
    tracer.trace_decision(f"L1 Metric feint: bars {bar + 1}-{bar + 2}, quavers 2+2+2; pulse returns at {bar + 3}")
    return (hemiola(start=start, pulse=_QUAVER, part=part, detached_gate=Fraction(9, 20)),)
