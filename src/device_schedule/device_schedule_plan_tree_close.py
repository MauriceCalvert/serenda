"""The D.close block's subtree in the trace (device_schedule_executor.md S8.4).

Split out of device_schedule_plan_tree (M008, when the tree took the breath plan): `i` is that module's TreeInputs,
typed loosely here to keep the import one-way. The V->I PAC is the piece's ending gesture (the plagal IV->I tag was
removed, operator ear 2026-07-15): no figuration follows the close.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from common.domain import CadenceSpec
from device_schedule.device_schedule_device_rules import phase_rules, picardy_active
from planner.key_planner import is_major
from tracer_tree import DOT, TraceNode

if TYPE_CHECKING:
    from device_schedule.device_schedule_plan_tree import TreeInputs


def close_node(i: "TreeInputs") -> TraceNode:
    """The close block: its rules (R.picardy shown active or not), its cadence tells, its realise leaf."""
    c: CadenceSpec = i.cadence
    cstart, cend = c.bar - c.bars + 1, c.bar
    minor: bool = not is_major(key=i.brief.home_key)
    active: str = "active" if picardy_active(is_minor=minor) else f"inactive: {'minor' if minor else 'major'}"
    labels: str = "  ".join(f"{r.name}{r.scope.label()}" for r in phase_rules(i.recipes, phase="close"))
    rules = TraceNode(label=f"rules    {labels}  (minor only -- {active})")
    tells = TraceNode(label=f"tells    {_tells_line(c)}")
    # A re-barred compound close (his ruling (a1)) is named by its source, since it shares its native's BWV (D003).
    cut: str = (f"  (retrieved BWV {c.retrieved.name}: its slice's natives cannot vary)"
                if c.retrieved is not None and c.retrieved.rebarred_from is not None else "")
    realise = TraceNode(label=f"realise  cadence  bars {cstart}-{cend}{cut}")
    return TraceNode(
        label=f"b{cstart}-{cend}   D.close   final PAC (home {i.brief.home_key})",
        children=(rules, tells, realise))


def _tells_line(c: CadenceSpec) -> str:
    parts: list[str] = ([f"suspension-{c.suspension}"] if c.suspension else []) + list(c.tells)
    return f" {DOT} ".join(parts) if parts else "(none)"
