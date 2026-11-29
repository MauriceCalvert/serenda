"""The `lines_lead` lead schedule (stage O, ruling O7 of 2026-10-02: the manuals lead, the pedal is guaranteed a turn).

Falsifiers on the organ trio (manual_1 = 0, manual_2 = 1, pedal = 2, the foundation): the pedal never leads a rotating
entry when the exposition already gave it its turn; it leads exactly one when the exposition did not; REJECT a plan
whose events leave the pedal no two-bar turn, and a formation that states no tenure.
"""
import random

import pytest

from common.formation_load import load_formation
from planner.lead_lines_plan import foundation_events, lines_lead_schedule

_EVENTS: list[int] = [10, 18, 26]
_BODY_END: int = 34


def check_the_pedal_leads_no_rotating_entry_when_the_exposition_gave_it_its_turn() -> None:
    """Exposition 1 (I), 3 (II), 5 (pedal): two-bar gaps, so the pedal's own turn runs 5..10."""
    for seed in range(8):
        schedule = lines_lead_schedule(exposition=[(1, 0), (3, 1), (5, 2)], events=_EVENTS,
                                       formation=load_formation("organ_trio"), rng=random.Random(seed), fixed={},
                                       body_end=_BODY_END)
        assert schedule.strategy == "lines_lead" and 2 not in schedule.order, (seed, schedule)


def check_the_pedal_leads_exactly_one_rotating_entry_when_the_exposition_answered_inside_one_turn() -> None:
    """Exposition 1, 2, 3 answers inside part 0's turn, so the pedal is starved and one development event is its."""
    for seed in range(8):
        schedule = lines_lead_schedule(exposition=[(1, 0), (2, 1), (3, 2)], events=_EVENTS,
                                       formation=load_formation("organ_trio"), rng=random.Random(seed), fixed={},
                                       body_end=_BODY_END)
        assert schedule.order.count(2) == 1 and schedule.order[-1] != 2, (seed, schedule)


def check_the_recap_is_never_the_pedals_drawn_event() -> None:
    assert foundation_events(events=[10, 18, 26], body_end=34) == (0, 1)
    assert foundation_events(events=[10, 11, 26], body_end=34) == (1,)


def check_a_plan_that_leaves_the_pedal_no_turn_is_refused() -> None:
    """REJECT: the exposition answers inside one turn and the one development event is a bar before the recap."""
    with pytest.raises(AssertionError, match="can give it one"):
        lines_lead_schedule(exposition=[(1, 0), (2, 1), (3, 2)], events=[10, 11],
                            formation=load_formation("organ_trio"), rng=random.Random(1), fixed={}, body_end=_BODY_END)


def check_a_formation_with_no_tenure_runs_no_lines_lead() -> None:
    """REJECT: keyboard_3_woven (three single-part bodies on one harpsichord) states no tenure."""
    with pytest.raises(AssertionError, match="states no `tenure`"):
        lines_lead_schedule(exposition=[(1, 0), (2, 1), (3, 2)], events=_EVENTS,
                            formation=load_formation("keyboard_3_woven"), rng=random.Random(1), fixed={},
                            body_end=_BODY_END)
