"""Optional turns on the opening attacks of recognised returns."""

from fractions import Fraction
from dataclasses import replace

from common.constants_cadence import OPTIONAL_ORNAMENT_LIMITS
from common.domain_figure_plan import FigurePlan
from common.domain_metric_grouping import MetricGrouping
from output.ornament_realise import turn_attack_duration
from playability.ornament_timing import attack_spacing_allowed
from tracer import Tracer



def return_turn_allowed(*, plan: FigurePlan, bar: int, tempo_bpm: int, minimum_ms: int | None) -> bool:
    """The turn subdivides the first duration of the bar's planned rhythm cell."""
    return attack_spacing_allowed(duration=turn_attack_duration(plan.cells[bar][0]),
                                  tempo_bpm=tempo_bpm, minimum_ms=minimum_ms)


def returning_turns(*, plan: FigurePlan, spans: tuple[tuple[int, int], ...],
                    returns: frozenset[int], groupings: tuple[MetricGrouping, ...], rate: str,
                    tempo_bpm: int, minimum_ms: int | None, tracer: Tracer) -> FigurePlan:
    sites: list[int] = []
    for start, size in spans:
        for bar in range(start, start + size - 1):
            topic = plan.two_tunes[bar]
            if bar not in returns or topic is None or not topic.start:
                continue
            if plan.grips is not None and 0 in plan.grips.upper[bar]:
                continue
            if not return_turn_allowed(plan=plan, bar=bar, tempo_bpm=tempo_bpm, minimum_ms=minimum_ms):
                continue
            at = bar * sum(plan.cells[bar], Fraction(0))
            if any(g.start <= at < g.end for g in groupings):
                continue
            sites.append(bar)
    turns = tuple(sorted(sites)[-OPTIONAL_ORNAMENT_LIMITS[rate]:])
    if turns:
        tracer.trace_decision("L1 Optional return turns: " + ", ".join(str(bar + 1) for bar in turns))
    return replace(plan, turn_bars=turns)
