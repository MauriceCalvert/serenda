"""tools/research/nvoice_parts_ours.py: the every-part and mark report over our plans (nvoice_parts.md S4.2-S4.3, K2).

Must-reject first (E007): a piece whose `.trace` states other owner turns than the rebuilt plan is refused (the
report would measure another plan). Then the part runs, the trace reader and the every-part summary.
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_parts_ours as ours  # noqa: E402

from common.domain_owner_schedule import of_bars  # noqa: E402
from common.formation_load import load_formation  # noqa: E402
from nvoice_parts_lead import Turn  # noqa: E402

_SCHEDULE = of_bars(first_bar=1, owners=[0, 0, 1, 1, 1, 0], causes=["swap_turn", "swap_turn", "swap_turn",
                                                                      "migration", "migration", "spin"])


def _piece_files(tmp: Path, trace: str) -> Path:
    note = tmp / "prelude_C_1.note"
    note.write_text("offset,midi,duration,track\n0,72,1,0\n0,48,1,1\n", encoding="utf-8")
    note.with_suffix(".brief").write_text("genre: prelude\nseed: 1\nhome_key: C\nmetre: [4, 4]\n", encoding="utf-8")
    note.with_suffix(".trace").write_text(trace, encoding="utf-8")
    return note


def check_a_trace_that_is_not_the_rebuilt_plan_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    read = SimpleNamespace(plan=SimpleNamespace(owner_schedule=_SCHEDULE),
                           scoring=SimpleNamespace(formation=load_formation("keyboard_2")))
    monkeypatch.setattr(ours, "_plan", lambda note, brief: read)
    note = _piece_files(tmp_path, "turn b1-2  runner v0 (swap_turn)\nturn b3-6  runner v1 (migration)\n")
    with pytest.raises(AssertionError, match="not the composed .trace's"):
        ours.measure(note, SimpleNamespace(tenure_bars=2, echo_intervals=3))


def check_a_plan_with_no_owner_schedule_is_reported_as_such(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The imitative and woven Forms plan no owner schedule until T1 and W (the imitative owner turns moved to T1 at
    the parts core's K10, nvoice_parts.md S10.6 item 117), and the row says so, naming those stages."""
    monkeypatch.setattr(ours, "_plan", lambda note, brief: SimpleNamespace(plan=SimpleNamespace(owner_schedule=None)))
    row = ours.measure(_piece_files(tmp_path, ""), SimpleNamespace(tenure_bars=2, echo_intervals=3))
    assert "parts" not in row and "none" in str(row["owner_schedule"])
    assert "before T1 / W" in str(row["owner_schedule"]), row


def check_part_runs_merge_turns_of_one_owner_whatever_their_cause() -> None:
    assert ours.part_runs(_SCHEDULE) == [Turn(0, 0, 1), Turn(1, 2, 4), Turn(0, 5, 5)]


def check_the_trace_reader_takes_tree_and_flat_turn_lines() -> None:
    tree = chr(0x251C) + chr(0x2500)   # the plan tree's branch glyph (the file stays ASCII, L019)
    text = f"|  {tree} turn b1-2  runner v0 (swap_turn) | v1 peer\nL2p Texture turn b3-7  runner v1 (phase) | v0 peer\n"
    assert ours.traced_turns(text) == [(1, 2, 0, "swap_turn"), (3, 7, 1, "phase")]


def check_every_part_needs_a_tenure_run_entered_by_a_marked_handoff() -> None:
    runs = [Turn(0, 0, 1), Turn(1, 2, 4), Turn(0, 5, 5)]
    marked = ours.summarise(runs, [("echo",), ()], parts=2, tenure=2)
    assert marked["tenure_parts"] == [0, 1] and marked["every_part_tenure"]
    assert marked["marked_entry_parts"] == [1] and not marked["every_part_marked_entry"]
    assert marked["handoffs"] == 2 and marked["unmarked"] == 1 and marked["marks"]["echo"] == 1
    unmarked = ours.summarise(runs, [(), ()], parts=2, tenure=2)
    assert unmarked["marked_entry_parts"] == [] and unmarked["unmarked"] == 2
