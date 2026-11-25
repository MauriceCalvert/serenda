"""The trace tree's FIGURE, CLOCK and BREAK nodes: the head figure, the harmonic clock, the drawn
break plan, why a kept event left no mark and why a drawn event was dropped (D003).

Split out of device_schedule_plan_tree (M008): `i` is that module's TreeInputs, typed loosely
here to keep the import direction one way (plan_tree imports this, not the reverse).
"""
from __future__ import annotations

from common.figure_currency import cell_currency
from composition_model.device_schedule_shape import cell_shape
from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.domain_break_plan import SWELL_WHY_MEMBER, SWELL_WHY_REALISED
from planner.break_plan import PlannedEvent, dropped_clause
from planner.swell_corun import swell_clause
from planner.swell_corun_grammar import load_swell_corun, swell_corun_path
from planner.half_bar_clock import HALF_BAR
from register.chord_window import bar_windows
from tracer_tree import TraceNode


def figure_node(i) -> TraceNode:
    """The piece's HEAD figure: its shape class, currency and cell (device_schedule_shape draws the
    shape per piece; the cell's intervals are the mined statement)."""
    head = next((f.spun_cell for f in sorted(i.figurations, key=lambda f: f.start_bar)
                 if f.spun_cell is not None), None)
    if head is None:
        return TraceNode(label="FIGURE   none (no spun span)")
    # The sectional rhythm (planner.figure_rhythm_sections): each run of spans carrying one treatment, in bar order.
    runs: list[list] = []
    for f in sorted((f for f in i.figurations if f.figure_rhythm), key=lambda f: f.start_bar):
        if runs and runs[-1][2] == f.figure_rhythm:
            runs[-1][1] = f.start_bar + f.bars - 1
            continue
        runs.append([f.start_bar, f.start_bar + f.bars - 1, f.figure_rhythm,
                     " ".join(str(d) for d in f.spun_cell.durations)])
    rhythm: str = ("  rhythm " + " | ".join(f"b{a}-{b} {n} ({d})" for a, b, n, d in runs)) if runs else ""
    return TraceNode(label=f"FIGURE   {cell_shape(head)} {cell_currency(head)} cell {head.intervals}{rhythm}")


def clock_node(i) -> "TraceNode | None":
    """The HALF-BAR CLOCK, when the piece has one (prelude_break_plan.md S5.3 B3): how many spun bars
    change chord at the half, read off the planned grid. None on a bar-clock piece -- its trace is
    the one it always had, and its brief names the clock."""
    if i.brief.harmonic_rhythm != HALF_BAR:
        return None
    bars: list[int] = [b for f in i.figurations if f.spun_cell is not None
                       for b in range(f.start_bar, f.start_bar + f.bars)]
    split: int = sum(len(bar_windows(bar=b, bar_length=i.bar_length, grid=i.harmonic_grid)) > 1
                     for b in bars)
    return TraceNode(label=f"CLOCK    half_bar  {split} of {len(bars)} spun bars change chord at "
                           f"the half (a bar falling a fifth into the next holds its chord; the second "
                           f"chord never repeats the bar before's, and at a key seam it is a pivot)")


def break_node(i) -> TraceNode:
    """The drawn BREAK PLAN: the source piece and each KEPT event's crest bar and run (its
    realisation shows on the per-bar leaves -- a bass-led run -- and the peer), then every DROPPED
    event with its drawn crest and why (`dropped_clause`: a kind not built, or a migration the
    piece's contract forbids). A swell states its co-run outcome (A3b, `swell_corun.swell_clause`): the co-run's
    turn, part, pace and direction, or why it is unrealised."""
    p = i.break_plan
    events: str = "  ".join(_swell(i, e) if e.kind == "swell" else f"{e.kind}@b{e.bar} x{e.run}{_unrealised(i, e)}"
                            for e in p.events)
    dropped: str = dropped_clause(plan=p, contract=i.brief.contract)
    return TraceNode(label=(f"BREAK    from {p.member}: {events or 'flat'}{dropped}" if p.member
                            else "BREAK    none (no break grammar for this schedule_type)"))


def _swell(i, e: PlannedEvent) -> str:
    """The kept swell by its outcome (D003): realised, its co-run's part, pace and direction off the co-run spans'
    texture; unrealised, why. The member's co-run row is read only where the outcome names it."""
    p = i.break_plan
    corun = next((f.texture for f in i.figurations if f.figure_family == FIGURE_FAMILY_CORUN), None)
    member = (load_swell_corun(swell_corun_path(schedule_type=i.brief.schedule_type)).member(p.member)
              if p.swell.why in (SWELL_WHY_MEMBER, SWELL_WHY_REALISED) else None)
    return swell_clause(swell=e, outcome=p.swell, member=member, voice=None if corun is None else corun.principal,
                        material=None if corun is None else corun.corun)


def _unrealised(i, e: PlannedEvent) -> str:
    """Why a drawn event left no mark (D003): a migration whose bar lies in no swap ground. Re-derived from the
    same blocks the plan was placed on. (A swell states its outcome, `_swell`.)"""
    if e.kind == "migration" and not any(
            s <= e.bar < s + b and i.recipes.device(d).swap_period_bars is not None for s, b, d in i.blocks):
        return " (unrealised: no swap ground)"
    return ""
