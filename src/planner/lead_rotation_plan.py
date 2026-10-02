"""The `rotation` lead schedule of an imitative plan (T1b.2: output/nvoice_parts/t1/design.md S15; nvoice_parts.md S4.2).

`plan_lead_schedule`'s `rotation` branch. The exposition states the formation's lead cycle at its slots
(`entry_planner_spans.exposition_slots`); the rotating entries' bars are the development plan's causes and the
recap -- fixed before any lead is chosen, since a lead changes an entry's seat and never its bar -- so the law runs
here, once, and the schedule carries exactly one lead per rotating entry. The formation must state its `tenure`
bound: a formation that states none runs no `rotation` law (S4.2: the law draws from the formation's own spread).
Every part is seatable at every event until the seat probe lands with its inputs (T1c/T1d); the law reads it
through the `seatable` callable so nothing else changes then.
"""
import random
from collections.abc import Mapping, Sequence

from common.constants import LEAD_STRATEGY_ROTATION
from common.domain import LeadSchedule
from common.domain_formation import Formation
from planner.rotation_law import rotation_order


def rotation_schedule(*, exposition: Sequence[tuple[int, int]], events: Sequence[int], formation: Formation,
                      rng: random.Random, fixed: Mapping[int, int]) -> LeadSchedule:
    """The lead of each rotating entry at *events* under the `rotation` law (module docstring); *fixed* (event index ->
    part) are the leads the realiser fixes (`rotation_law.rotation_order`)."""
    assert formation.tenure is not None, (
        f"lead strategy {LEAD_STRATEGY_ROTATION!r} on formation {formation.name!r}, which states no `tenure`: the "
        f"rotation law draws each turn from the formation's own tenure bound (nvoice_parts.md S4.2) -- give the "
        f"formation a `tenure: [lo, hi]` or choose another lead strategy")
    eligible: list[int] = [formation.index(p) for p in formation.eligible]
    order, _turns = rotation_order(exposition=exposition, events=events, eligible=eligible,
                                   seatable=lambda _part, _event: True, tenure=formation.tenure, rng=rng,
                                   fixed=fixed, co_run=None)
    assert len(order) == len(events) >= 1, f"{len(order)} leads for {len(events)} rotating entries"
    return LeadSchedule(strategy=LEAD_STRATEGY_ROTATION, order=order)
