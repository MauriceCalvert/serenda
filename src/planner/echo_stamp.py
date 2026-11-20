"""The ECHO stamp (docs/Tier3_Design/figure_memory.md S5; A.0 R27): `echo` as a REPORTED hand-off mark, read off the
plan by CELL IDENTITY -- figure memory never produces it and nothing bends to make it.

An owner turn that hands over (its owner is not the previous turn's) is marked `echo` iff its first FULL statement is
the same DRAWN cell as the outgoing turn's last FULL statement: the same diatonic interval run as drawn (the span's
`spun_cell`, before any voicing, snap or weave) and the same durations, the relief scale included -- whatever the
runner's role, anchor or voicing. A FULL statement states every note of the cell: it starts on the tiling (a window's
B3 refit tail is no statement of its own, but the continuation of one begun earlier in the bar) and is not cut by the
barline; a turn holds whole bars and no statement crosses a barline, so none is cut by the turn's end. A side with no
full statement (a pedal phase: its figure is the VM's) leaves the turn unmarked.

A PHRASE BREATH cuts the figure at its approach P (stage BR, the BR design's S4.4): a statement is FULL iff it starts
on the tiling before P and ends by `min(barline, P)`, the statements the breath window's `RunnerPlan` records; a turn
whose outgoing last full statement a breath cuts reads its last full one before it.

The statements are read from the line-plan door's RUNNER windows (fill 1, `planner.spun_runner_plan`); a preset whose
`handoffs.palette` names no `echo` gets no mark. Run where each model hands its owner schedule to `PlanSpans`, after
fill 1 (device schedule: after `apply_gather`; the arch: before its turn lines are traced).
"""
from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

from common.constants_figuration import SPUN_FIGURE_FAMILIES
from common.constants_texture import HANDOFF_MARK_ECHO
from common.domain import FigurationSpec
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn
from realizer.spun_elaboration import bar_rhythm_cell
from register.span_frame import texture_of

# One full statement: (part, bar, start, the drawn interval run, its durations as stated in the bar).
_Full = tuple[int, int, Fraction, tuple[int, ...], tuple[Fraction, ...]]


def stamp_echo(*, owners: OwnerSchedule, figurations: list[FigurationSpec], palette: tuple[str, ...],
               bar_length: Fraction) -> OwnerSchedule:
    """*owners* with `echo` on every hand-off between identical full statements (cell identity)."""
    if HANDOFF_MARK_ECHO not in palette:
        return owners
    full = sorted(_full_statements(figurations=figurations, bar_length=bar_length), key=lambda f: f[2])

    def inside(turn: OwnerTurn) -> list[tuple[tuple[int, ...], tuple[Fraction, ...]]]:
        return [(f[3], f[4]) for f in full if f[0] == turn.owner and turn.start <= f[1] < turn.start + turn.bars]
    turns = owners.turns
    marked = [turn if i == 0 or turn.owner == turns[i - 1].owner or not inside(turns[i - 1]) or not inside(turn)
              or inside(turns[i - 1])[-1] != inside(turn)[0] else replace(turn, mark=turn.mark | {HANDOFF_MARK_ECHO})
              for i, turn in enumerate(turns)]
    return replace(owners, turns=tuple(marked))


def _full_statements(*, figurations: list[FigurationSpec], bar_length: Fraction) -> list[_Full]:
    """Every full statement of every spun span's runner, from its runner windows on the door."""
    out: list[_Full] = []
    for fg in (fg for fg in figurations if fg.figure_family in SPUN_FIGURE_FAMILIES):
        assert fg.gait_variant is not None and fg.gait_variant.line_plan is not None and fg.spun_cell is not None, (
            f"the spun span at bar {fg.start_bar} reached the echo stamp with no line-plan door or no cell: fill 1 "
            f"(planner.spun_runner_plan) runs first")
        runner = texture_of(spec=fg).runner
        for bar in range(fg.start_bar, fg.start_bar + fg.bars):
            cell = bar_rhythm_cell(cell=fg.spun_cell, bar=bar, relief_bars=fg.relief_bars) if fg.elaborate or fg.relief_bars else fg.spun_cell
            span = sum(cell.durations, Fraction(0))
            windows = [w for (b, _w), w in sorted(fg.gait_variant.line_plan[runner].items()) if b == bar]
            limit = min([bar * bar_length] + [w.breath.breath.approach for w in windows if w.breath is not None])
            starts = [t for t in ((bar - 1) * bar_length + j * span for j in range(math.ceil(bar_length / span)))
                      if t < limit]
            assert windows and all(w.runner is not None and (w.runner.opening is None) == (not any(
                w.win_start <= t < w.win_end for t in starts)) for w in windows), (
                f"bar {bar}: the door's runner windows of v{runner} disagree with the cell's tiling before "
                f"{limit} (S3.5; a breath's window records only the statements starting before its approach)")
            out.extend((runner, bar, t, fg.spun_cell.intervals, cell.durations) for w in windows for t in starts
                       if w.win_start <= t < w.win_end and t + span <= limit)
    return out
