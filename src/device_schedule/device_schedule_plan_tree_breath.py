"""The trace tree's phrase-breath nodes (stage BR, the BR design's S8): the piece's `L2br Breath plan` line as a
child of the root, and each breath's `L2br Breath` line as a BREATH node in the device block whose bars hold it, right
after its bar's leaf (`device_schedule_plan_tree_block.block_node`). Tree mode drops flat `trace_decision` lines, so
the device walk states its breaths here, read off the frozen plan's `BreathPlan` (`FormalPlan.breath_plan`); the text
is `planner.phrase_breath_trace`'s, the arch's flat lines' own. Both nodes are interior children, so no line the tree
printed before them changes its connector.

Split out of device_schedule_plan_tree (M008): `i` is that module's TreeInputs, typed loosely here to keep the
import direction one way (plan_tree imports this, not the reverse).
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from common.domain_breath_plan import BreathPlan
from planner.phrase_breath_trace import breath_line, plan_line
from tracer_tree import TraceNode

if TYPE_CHECKING:
    from device_schedule.device_schedule_plan_tree import TreeInputs


def breath_plan_node(i: "TreeInputs") -> TraceNode:
    """The piece's breath plan line, refused unless every breath lies in one of the tree's device blocks -- a
    BREATH node outside its span would explain a bar the tree never draws."""
    blocks = tuple(i.blocks)
    for breath in i.breath_plan.breaths:
        assert any(start <= breath.bar < start + bars for start, bars, _device in blocks), (
            f"the breath at bar {breath.bar} lies in no device block {[(s, s + n - 1) for s, n, _d in blocks]}: a "
            f"BREATH node is drawn under the block holding its bar")
    return TraceNode(label=plan_line(i.breath_plan))


def breath_nodes(*, plan: BreathPlan, bar: int) -> tuple[TraceNode, ...]:
    """The BREATH node of the breath landing in *bar*, if any (a piece breathes at most once a bar)."""
    return tuple(TraceNode(label=breath_line(b, plan)) for b in plan.breaths if b.bar == bar)
