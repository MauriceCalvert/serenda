"""Regroup a solo passage after its pulse is established and before its exit."""

from fractions import Fraction

from common.domain_frame import FramePlan
from common.domain_line_note import LineNote
from common.domain_metric_grouping import MetricGrouping, hemiola
from tracer import Tracer


def passage_feint(*, plan: FramePlan, line: list[LineNote], part: int,
                  tracer: Tracer) -> tuple[MetricGrouping, ...]:
    """Choose the first interior pair carried by a single pinned figure."""
    numerator, denominator = plan.draw.metre
    if numerator != 3:
        return ()
    pulse = Fraction(1, denominator)
    bar_length = 3 * pulse
    attacks = {note.onset for note in line}
    for passage in plan.passages:
        if passage.pin is None:
            continue
        for first in range(passage.first_bar + 1, passage.last_bar - 1):
            start = (first - 1) * bar_length
            if all(start + k * pulse in attacks for k in range(7)):
                tracer.trace_decision(
                    f"L1 Metric feint: pin passage bars {first}-{first + 1}; pulse returns at {first + 2}")
                return (hemiola(start=start, pulse=pulse, part=part, detached_gate=Fraction(3, 4)),)
    return ()
