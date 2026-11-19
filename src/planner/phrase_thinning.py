"""Let a returned figure give way to the lead alone before accompaniment resumes."""
from dataclasses import replace
from fractions import Fraction

from common.domain_figure_plan import FigurePlan
from common.domain_presence import PRESENCE_CAUSE_THINNING, PresenceRest
from tracer import Tracer


def thin_return(*, plan: FigurePlan, topic_start: int | None, spans: tuple[tuple[int, int], ...],
                part: int, tracer: Tracer) -> tuple[FigurePlan, tuple[PresenceRest, ...]]:
    if topic_start is None:
        return plan, ()
    bar = topic_start + 2
    if not any(start <= topic_start and bar + 1 < start + size for start, size in spans):
        return plan, ()
    if plan.two_tunes[bar] is not None:
        return plan, ()
    grips = plan.grips
    if grips is not None:
        rows = {key: getattr(grips, key)[:bar] + (value,) + getattr(grips, key)[bar + 1:]
                for key, value in (("lower", ()), ("lower_u", ()), ("lower_keep", ()), ("lower_restrike", False))}
        plan = replace(plan, grips=replace(grips, **rows))
    length = sum(plan.cells[bar], Fraction(0))
    tracer.trace_decision(f"L1 Return thinning: part {part} silent in bar {bar + 1}; resumes at bar {bar + 2}")
    return plan, (PresenceRest(part, bar * length, (bar + 1) * length, PRESENCE_CAUSE_THINNING),)
