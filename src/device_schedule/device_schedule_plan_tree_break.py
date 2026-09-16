"""The trace tree's BREAK node: the drawn break plan and why an event left no mark (D003).

Split out of device_schedule_plan_tree (M008): `i` is that module's TreeInputs, typed loosely
here to keep the import direction one way (plan_tree imports this, not the reverse).
"""
from __future__ import annotations

from composition_model.device_schedule_currency import cell_currency
from composition_model.device_schedule_pedal import pedal_blocks
from composition_model.device_schedule_shape import cell_shape
from planner.break_plan import PlannedEvent, swell_block
from tracer_tree import TraceNode


def figure_node(i) -> TraceNode:
    """The piece's HEAD figure: its shape class, currency and cell (device_schedule_shape draws the
    shape per piece; the cell's intervals are the mined statement)."""
    head = next((f.spun_cell for f in sorted(i.figurations, key=lambda f: f.start_bar)
                 if f.spun_cell is not None), None)
    if head is None:
        return TraceNode(label="FIGURE   none (no spun span)")
    return TraceNode(label=f"FIGURE   {cell_shape(head)} {cell_currency(head)} cell {head.intervals}")


def break_node(i) -> TraceNode:
    """The drawn BREAK PLAN: the source piece and each event's crest bar and run (its
    realisation shows on the per-bar leaves -- a bass-led run, F.subject/2 -- and the peer)."""
    p = i.break_plan
    events: str = "  ".join(f"{e.kind}@b{e.bar} x{e.run}{_unrealised(i, e)}" for e in p.events)
    return TraceNode(label=(f"BREAK    from {p.member}: {events or 'flat'}" if p.member
                            else "BREAK    none (no break grammar for this schedule_type)"))


def _unrealised(i, e: PlannedEvent) -> str:
    """Why a drawn event left no mark (D003): a swell with no climax-eligible block after the
    ground (a short piece: every tail block ends past the closing bound), or a migration whose bar
    lies in no swap ground. Re-derived from the same blocks the plan was placed on."""
    if e.kind == "swell" and swell_block(
            blocks=list(i.blocks), crest_bar=e.bar, total_bars=i.total_bars,
            exempt=pedal_blocks(blocks=list(i.blocks))) is None:
        return " (unrealised: no eligible block)"
    if e.kind == "migration" and not any(
            s <= e.bar < s + b and i.recipes.device(d).swap_period_bars is not None for s, b, d in i.blocks):
        return " (unrealised: no swap ground)"
    return ""
