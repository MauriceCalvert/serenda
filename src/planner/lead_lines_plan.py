"""The `lines_lead` lead schedule of an imitative plan (stage O, operator ruling O7 of 2026-10-02: the manuals lead,
the pedal is guaranteed a turn; output/nvoice_parts/o/design.md; nvoice_parts.md S4.2).

The formation's LINE parts rotate the lead under the `rotation` law (`rotation_law.rotation_order`); the FOUNDATION
leads only at an event fixed to it, and holds at least one turn of `MIN_TURN_BARS` or more per piece. Bach's organ
trios give the pedal ~4.5% of their bars (the two_manual census), where an equal rotation gives it about a third.

The foundation's events are first the realiser's fixed ones (the woven stretto, whose one geometry the foundation
leads, T1d.2a); the exposition states every part once and may already give it its turn. Where the law then leaves the
foundation starved, ONE development event -- drawn FIRST on the Form's lead stream, so the plan is deterministic per
seed (A005) -- is fixed to it and the law runs again. An event qualifies when the next event (or the body's end) lies
`MIN_TURN_BARS` or more after it, so the foundation's turn can be a turn; a plan with none is REFUSED (L030).
"""
from collections.abc import Mapping, Sequence

from common.constants import LEAD_STRATEGY_LINES_LEAD
from common.domain import LeadSchedule
from common.domain_formation import Formation
from planner.lead_guarantee import starved_parts
from planner.rotation_law import MIN_TURN_BARS, Turn, rotation_order
from rng import RngSource


def foundation_events(*, events: Sequence[int], body_end: int) -> tuple[int, ...]:
    """The development events (never the recap, the last) whose next event, or the body's end, lies `MIN_TURN_BARS`
    or more on: where a foundation turn fixed there can be a turn."""
    ends = list(events[1:]) + [body_end]
    return tuple(i for i in range(len(events) - 1) if ends[i] - events[i] >= MIN_TURN_BARS)


def _run(*, exposition: Sequence[tuple[int, int]], events: Sequence[int], formation: Formation, eligible: list[int],
         rng: RngSource, fixed: Mapping[int, int]) -> tuple[tuple[int, ...], list[Turn]]:
    """The rotation law with the foundation seatable only at the events *fixed* to it."""
    assert formation.tenure is not None, "checked by the caller"
    foundation: int = formation.foundation()
    own: frozenset[int] = frozenset(i for i, part in fixed.items() if part == foundation)
    return rotation_order(exposition=exposition, events=events, eligible=eligible,
                          seatable=lambda part, event: part != foundation or event in own,
                          tenure=formation.tenure, rng=rng, fixed=fixed, co_run=None)


def lines_lead_schedule(*, exposition: Sequence[tuple[int, int]], events: Sequence[int], formation: Formation,
                        rng: RngSource, fixed: Mapping[int, int], body_end: int) -> LeadSchedule:
    """The lead of each rotating entry at *events* under `lines_lead` (module docstring); *body_end* is one past the
    last body bar."""
    assert formation.tenure is not None, (
        f"lead strategy {LEAD_STRATEGY_LINES_LEAD!r} on formation {formation.name!r}, which states no `tenure`: the "
        f"lines rotate under the rotation law, which draws each turn from the formation's tenure bound "
        f"(nvoice_parts.md S4.2) -- give the formation a `tenure: [lo, hi]` or choose another lead strategy")
    foundation: int = formation.foundation()
    eligible: list[int] = [formation.index(p) for p in formation.eligible]
    assert foundation in eligible and len(eligible) >= 3, (
        f"formation {formation.name!r}: `lines_lead` rotates two or more line parts and guarantees the foundation a "
        f"turn, so its `eligible` must hold the foundation and two lines; it holds {list(formation.eligible)}")
    free: list[int] = [i for i in foundation_events(events=events, body_end=body_end) if i not in fixed]
    pick: int | None = free[rng.randrange(len(free))] if free else None
    order, turns = _run(exposition=exposition, events=events, formation=formation, eligible=eligible, rng=rng,
                        fixed=fixed)
    if starved_parts(turns=turns, eligible=[foundation], body_end=body_end):
        assert pick is not None, (
            f"formation {formation.name!r}: the foundation holds no turn of {MIN_TURN_BARS} bars and no development "
            f"event among {list(events)} can give it one (lines_lead, ruling O7): the Form's events must change (L030)")
        order, turns = _run(exposition=exposition, events=events, formation=formation, eligible=eligible, rng=rng,
                            fixed={**fixed, pick: foundation})
    assert not starved_parts(turns=turns, eligible=[foundation], body_end=body_end), (
        f"formation {formation.name!r}: the foundation's fixed turn is under {MIN_TURN_BARS} bars in {turns} "
        f"(lines_lead, ruling O7) (L030)")
    assert len(order) == len(events) >= 1, f"{len(order)} leads for {len(events)} rotating entries"
    return LeadSchedule(strategy=LEAD_STRATEGY_LINES_LEAD, order=order)
