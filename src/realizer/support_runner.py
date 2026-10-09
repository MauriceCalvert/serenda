"""The RUNNER's onsets over a struck support (docs/Tier3_Design/toccata.md S6d.3, S6e.4): the span in the plan's one
note value per bar, read by the four-part support (`realizer.realize_support_inner`), whose runner the head search
plans (`realizer.support_beats`). The two-part support's runner planner went with it (2026-10-09: every sectional
support carries inner parts).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_support import SupportPlan


def runner_onsets(*, plan: SupportPlan, start: Fraction, bar: Fraction) -> list[tuple[Fraction, Fraction]]:
    """(onset, value) of every runner note: each bar in its planned value."""
    out: list[tuple[Fraction, Fraction]] = []
    for b, value in enumerate(plan.values):
        count: Fraction = bar / value
        assert count.denominator == 1, f"support {plan.draw.witness}: value {value} does not tile a bar of {bar}"
        out.extend((start + b * bar + j * value, value) for j in range(int(count)))
    return out
