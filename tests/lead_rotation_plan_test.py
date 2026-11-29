"""The `rotation` lead schedule and its guarantee in the plan (T1b.2, nvoice_parts.md S4.2; T1 design S15).

Falsifiers: one lead per rotating entry; REJECT the law on a formation that states no tenure (every shipped one but
the trio sonata); the owner-turn emitter's guarantee REJECTS a part with no two-bar turn of its own under `rotation`
and is silent otherwise.
"""
import random

import pytest

from common.formation_load import load_formation
from common.testing.dto_builders import a_entry_spec
from planner.entry_rotation_turns import entry_rotation_turns
from planner.lead_rotation_plan import rotation_schedule


def check_the_trio_sonata_gets_one_lead_per_rotating_entry() -> None:
    """Exposition 1, 2, 3 (a one-bar frame: one turn with answers), rotating entries at 10, 18, 26."""
    schedule = rotation_schedule(exposition=[(1, 0), (2, 1), (3, 2)], events=[10, 18, 26],
                                 formation=load_formation("trio_sonata"), rng=random.Random(5), fixed={})
    assert schedule.strategy == "rotation" and len(schedule.order) == 3, schedule
    assert schedule.order[0] != 0, f"part 0 holds the exposition's turn, so another part takes bar 10: {schedule}"


def check_a_formation_with_no_tenure_runs_no_rotation_law() -> None:
    """REJECT: keyboard_3_woven (three single-part bodies on one harpsichord) states no tenure (trio_3 now does, Bach's
    trio turn bounds), so `rotation` is refused by name."""
    with pytest.raises(AssertionError, match="states no `tenure`"):
        rotation_schedule(exposition=[(1, 0), (2, 1), (3, 2)], events=[10],
                          formation=load_formation("keyboard_3_woven"), rng=random.Random(5), fixed={})


def check_the_guarantee_refuses_a_part_without_a_turn_under_rotation() -> None:
    """Exposition 1 (v0), 2 (v1), 3 (v2) answers inside one turn; a starving development, rotating entries 6 (v1) and
    7 (v0) over 8 bars, leaves part 1 a one-bar turn and part 2 none. Under the rotation guarantee that is REFUSED;
    without it the plan stands (the pre-core genres report, never refuse)."""
    entries = [a_entry_spec(bar=1, lead_voice=0, cause="exposition"),
               a_entry_spec(bar=2, lead_voice=1, cause="exposition"),
               a_entry_spec(bar=3, lead_voice=2, cause="exposition"),
               a_entry_spec(bar=6, lead_voice=1), a_entry_spec(bar=7, lead_voice=0)]
    with pytest.raises(AssertionError, match=r"parts \[1, 2\]"):
        entry_rotation_turns(entries=entries, episodes=[], total_bars=8, voice_count=3, rotation=True)
    entry_rotation_turns(entries=entries, episodes=[], total_bars=8, voice_count=3, rotation=False)
