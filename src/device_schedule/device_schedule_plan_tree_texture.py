"""The trace tree's TEXTURE node (prelude_voices.md S4.4 Trace, S10 S1.0 C5): the piece's owner turns, one
child line each, read off the planned span textures -- so the tree states who runs the figure and why before
any note exists (D003). Tree mode drops flat `trace_decision` lines, so the device walk states its turns here.

Split out of device_schedule_plan_tree (M008): `i` is that module's TreeInputs, typed loosely here to keep the
import direction one way (plan_tree imports this, not the reverse).
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from planner.texture_plan import turn_line
from tracer_tree import TraceNode

if TYPE_CHECKING:
    from device_schedule.device_schedule_plan_tree import TreeInputs


def texture_node(i: "TreeInputs") -> TraceNode:
    """TEXTURE  <preset>  N owner turns, with one `turn b<s>-<e>  runner vR (cause) | vP ... principal` child
    per turn of the plan's owner schedule (`texture_plan.turn_line`, every covered span's principal)."""
    schedule = i.owner_schedule
    assert schedule is not None, "a device_schedule plan carries its owner schedule; the tree has none to state"
    children = tuple(TraceNode(label=turn_line(turn=t, spans=list(i.figurations))) for t in schedule.turns)
    return TraceNode(label=f"TEXTURE  {i.brief.texture}  {len(schedule.turns)} owner turns", children=children)
