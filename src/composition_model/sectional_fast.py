"""The FAST section's idea (docs/Tier3_Design/toccata.md S6s.2 item 2, S6s.7), the `fast_arioso` idiom's first section:
ONE subject in its four forms over two turns and a liquidation (`planner.fast_plan`), judged and yielded by the
ARIOSO's own carrier test (`composition_model.sectional_arioso.plays`, S4f.1, his "fix the bass carrier").

- **In its carrier:** a half bar of S or I plays in the top, of AS or AI in the BASS -- the top by
  `chordal_figure.playable_top` and `ornament_devices.clean`, the bass also by `chordal_bass.bass_plays`, the test
  `plan_bass` realises it by. S6s.7 cause 2: scored on the top alone, D/1004's every answer held its root.
- **The subject:** the first of the section's draw order (`fast_plan.draw_order` over `fast_plan.subjects`, Bach's
  counts) whose every half bar plays in its carrier, the last against the arioso's first slot; where none does, the
  one playing the most, the earlier on a tie, traced.
- **A half bar that cannot play** yields as the arioso's do: to another form of the same subject, the top forms first,
  so a bass answer the bass cannot play hands the figure to the top; never to another cell; the chord held as the last
  resort (`sectional_arioso.plays` returns None, the role stands).
"""
from __future__ import annotations

from collections.abc import Callable

from common.domain import HarmonicSlot, ResolvedBrief
from common.domain_chordal import ChordalStrike
from composition_model.sectional_arioso import BassRoom, Strikes, plays
from composition_model.sectional_layout import Layout
from planner.arioso_plan import BASS, TOP
from planner.cell_rows import CellRow
from planner.fast_plan import TURN_BARS, carriers, devices, draw_order, fast_roles, fast_section_ideas, subjects
from planner.idea_plan import Idea, Role
from tracer import Tracer


def _best(order: tuple[CellRow, ...], *, score: Callable[[CellRow], int], whole: int) -> tuple[CellRow, int]:
    """The first of *order* scoring *whole*, else the highest scoring, the earlier on a tie."""
    best: tuple[CellRow, int] | None = None
    for c in order:
        n: int = score(c)
        if n == whole:
            return c, n
        if best is None or n > best[1]:
            best = (c, n)
    assert best is not None, "the fast section draws from an empty pool"
    return best


def fast_ideas(*, layout: Layout, brief: ResolvedBrief, strikes: tuple[ChordalStrike, ...],
               slots: tuple[HarmonicSlot, ...], bass: BassRoom,
               tracer: Tracer) -> tuple[tuple[Idea, ...], tuple[Role, ...]]:
    """The fast section's ideas and its half bars' roles as they play (module docstring); *strikes* and *slots* are the
    whole body's, the section their first half bars (its last reads the arioso's first slot as the next)."""
    assert layout.slow_start is not None, "the fast section is the `fast_arioso` body's; this body has none"
    start, bars = layout.body_start, layout.slow_start - layout.body_start
    assert len(strikes) == len(slots) > 2 * bars, f"{len(strikes)} strikes for a fast section of {bars} bars and more"
    at = Strikes(strikes=strikes, slots=slots, bass=bass)
    in_bass: tuple[bool, ...] = carriers(bars=bars)
    order = draw_order(subjects(layout.cells, fast=layout.fast), seed=brief.seed)

    def roles(subject: CellRow) -> tuple[Role, ...]:
        return fast_roles(subject, bars=bars, turn_devices=devices(subject, seed=brief.seed))

    def played(subject: CellRow) -> tuple[Role | None, ...]:
        return tuple(plays(Role(r.cell, r.kind), k=k, at=at, carrier=BASS if b else TOP)
                     for k, (r, b) in enumerate(zip(roles(subject), in_bass)))

    subject, n = _best(order, score=lambda c: sum(r is not None for r in played(c)), whole=2 * bars)
    turn_devices = devices(subject, seed=brief.seed)
    halves: list[Role] = [plays(r, k=k, at=at, carrier=BASS if b else TOP) or r
                          for k, (r, b) in enumerate(zip(roles(subject), in_bass))]
    tracer.trace_decision(
        f"L2s fast section bars {start}-{start + bars - 1}: one subject {[str(o) for o in subject.top.onsets]} "
        f"steps {list(subject.top.steps)}, bass {[str(o) for o in subject.bass.onsets]} ({', '.join(subject.works)}), "
        f"turns {turn_devices[0]} then {turn_devices[1]}, a liquidation of {bars - 2 * TURN_BARS} bars; plays {n}/"
        f"{2 * bars} half bars in their carriers (of {len(order)} subjects); "
        f"{' '.join(h.kind[0] for h in halves)}")
    return fast_section_ideas(subject, start=start, bars=bars, turn_devices=turn_devices), tuple(halves)
