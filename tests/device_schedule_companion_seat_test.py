"""composition_model.device_schedule_seat._split_by_slot: splitting one ground span into
head/companion sub-spans by the per-bar figure schedule (planner_authority.md S13). The split
must PARTITION the span exactly -- every bar covered once, in order, its progression sliced to
match -- and assign each bar's cell from its slot, so the ground alternates two figures without
gaining or losing a note.
"""
from common.domain import FigurationSpec, GestureCell
from composition_model.device_schedule_seat import _split_by_slot
from planner.figure_slot_schedule import FIGURE_COMPANION, FIGURE_HEAD

_HEAD = GestureCell(intervals=(1, 1, 1), durations=(1, 1, 1, 1))
_COMPANION = GestureCell(intervals=(-1, -1, -1), durations=(1, 1, 1, 1))


def _span(start: int, bars: int) -> FigurationSpec:
    return FigurationSpec(
        start_bar=start, bars=bars, from_key="C", lead_voice=0,
        progression=tuple(range(start, start + bars)), spun_cell=_HEAD,
        lead_role="soprano", spun_develop="descend")


def _slots(start: int, pattern: list[int]) -> dict[int, int]:
    return {start + i: s for i, s in enumerate(pattern)}


def check_split_partitions_the_span_exactly() -> None:
    """Every bar is covered once, contiguously, and the sliced progressions concatenate back to
    the original -- no bar dropped or duplicated. Falsifiable against an off-by-one slice."""
    spec = _span(2, 6)                                   # bars 2..7
    slots = _slots(2, [FIGURE_HEAD, FIGURE_HEAD, FIGURE_COMPANION, FIGURE_COMPANION,
                       FIGURE_HEAD, FIGURE_HEAD])
    out = _split_by_slot(spec=spec, figure_slots=slots, head=_HEAD, companion=_COMPANION)
    assert sum(s.bars for s in out) == spec.bars
    covered = [b for s in out for b in range(s.start_bar, s.start_bar + s.bars)]
    assert covered == list(range(2, 8)), f"bars not partitioned in order: {covered}"
    assert tuple(d for s in out for d in s.progression) == spec.progression, "progression scrambled"


def check_split_assigns_the_right_cell_per_slot() -> None:
    """A head bar renders the head cell, a companion bar the companion -- the whole point.
    Falsifiable against a split that leaves every sub-span on one cell."""
    spec = _span(1, 4)
    slots = _slots(1, [FIGURE_HEAD, FIGURE_COMPANION, FIGURE_COMPANION, FIGURE_HEAD])
    out = _split_by_slot(spec=spec, figure_slots=slots, head=_HEAD, companion=_COMPANION)
    per_bar = {b: s.spun_cell for s in out for b in range(s.start_bar, s.start_bar + s.bars)}
    assert per_bar == {1: _HEAD, 2: _COMPANION, 3: _COMPANION, 4: _HEAD}


def check_maximal_runs_are_not_over_split() -> None:
    """Adjacent bars of the same slot stay ONE sub-span (a spec per BAR would multiply the plan).
    Falsifiable against a per-bar split."""
    spec = _span(1, 5)
    slots = _slots(1, [FIGURE_COMPANION, FIGURE_COMPANION, FIGURE_COMPANION,
                       FIGURE_HEAD, FIGURE_HEAD])
    out = _split_by_slot(spec=spec, figure_slots=slots, head=_HEAD, companion=_COMPANION)
    assert [(s.start_bar, s.bars) for s in out] == [(1, 3), (4, 2)], "runs not maximal"


def check_all_head_span_stays_one_span() -> None:
    """A span with no companion bar (an episode absent from the schedule) returns a single head
    span -- unchanged placement, the head cell. Falsifiable against a spurious split."""
    spec = _span(34, 3)                                  # not in the schedule at all
    out = _split_by_slot(spec=spec, figure_slots={}, head=_HEAD, companion=_COMPANION)
    assert len(out) == 1
    assert (out[0].start_bar, out[0].bars, out[0].spun_cell) == (34, 3, _HEAD)


def check_per_span_fields_are_preserved() -> None:
    """A sub-span inherits the parent's per-span constants (key, lead role, develop mode)."""
    spec = _span(1, 4)
    slots = _slots(1, [FIGURE_HEAD, FIGURE_COMPANION, FIGURE_HEAD, FIGURE_COMPANION])
    out = _split_by_slot(spec=spec, figure_slots=slots, head=_HEAD, companion=_COMPANION)
    for s in out:
        assert (s.from_key, s.lead_role, s.spun_develop) == ("C", "soprano", "descend")
