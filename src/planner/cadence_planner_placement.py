"""Cadence placement helpers: interior budget, budget demotion and overlap
resolution. Extracted from cadence_planner.py so `plan_cadences` stays within
the M008 statement cap; the placement and demotion logic is byte-identical to
the pre-split single function. Spec: docs/Tier4_Specs/cadence_planner.md.
"""

import logging

from common.constants import CADENCE_BUDGET_BARS_PER
from common.domain import CadenceSpec
from tracer import Tracer

_logger: logging.Logger = logging.getLogger(__name__)


def cadence_budget(total_bars: int) -> int:
    """Interior cadence budget (v1.3 item 2, OD-2 ruling):
    max(1, total_bars // CADENCE_BUDGET_BARS_PER), divisor 14:
    e.g. 2 for a 30-bar piece, 3 for a 42-bar."""
    return max(1, total_bars // CADENCE_BUDGET_BARS_PER)


def apply_budget_demotion(
    *,
    candidates: list[tuple[float, int, str, str]],
    total_bars: int,
    tracer: Tracer,
) -> list[tuple[float, int, str, str]]:
    """Keep only the highest-tension arrivals that fit the budget; the rest
    become passing modulations (v1.3 item 2). Extracted verbatim from
    `plan_cadences`: lowest-tension arrivals demote first, ties break on bar."""
    budget: int = cadence_budget(total_bars=total_bars)
    if len(candidates) > budget:
        by_tension: list[tuple[float, int, str, str]] = sorted(
            candidates, key=lambda c: (c[0], c[1]),
        )
        demoted: list[tuple[float, int, str, str]] = by_tension[
            : len(candidates) - budget
        ]
        for tension, bar, slot, local_key in demoted:
            tracer.trace_decision(
                f"L2 Cadence bar {bar} {local_key} {slot} demoted: "
                f"passing modulation (budget {budget}, tension "
                f"{tension:.2f})"
            )
            _logger.info(
                "cadence at bar %d demoted to passing modulation "
                "(budget %d, tension %.2f)", bar, budget, tension,
            )
        kept: set[int] = {c[1] for c in by_tension[len(candidates) - budget:]}
        candidates = [c for c in candidates if c[1] in kept]
    return candidates


def resolve_overlaps(*, specs: list[CadenceSpec]) -> list[CadenceSpec]:
    """Drop the earlier cadence when two specs' bar ranges collide, returning the
    surviving specs sorted by bar. Extracted verbatim from `plan_cadences`: the
    overlapping earlier arrival is treated as a passing modulation."""
    accepted: list[CadenceSpec] = []
    for spec in sorted(specs, key=lambda s: s.bar):
        rng: set[int] = set(range(spec.bar - spec.bars + 1, spec.bar + 1))
        collision: CadenceSpec | None = None
        for prev in accepted:
            if rng & set(range(prev.bar - prev.bars + 1, prev.bar + 1)):
                collision = prev
                break
        if collision is not None:
            _logger.warning(
                "cadence at bar %d (%s) demoted: overlaps cadence at bar %d; "
                "key arrival treated as passing modulation",
                collision.bar, collision.cadence_type, spec.bar,
            )
            accepted.remove(collision)
        accepted.append(spec)
    return sorted(accepted, key=lambda s: s.bar)
