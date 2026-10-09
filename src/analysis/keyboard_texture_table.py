"""The per-movement fold of the right hand's figure facts, and the per-metre table (scarlatti_genre.md S2.7).

`movement_figures` reads one movement's bars with `analysis.keyboard_texture`'s comparisons; `figure_table` folds
a metre's movements into the `figure_plan.yaml` table `planner.figure_plan_load` reads. Split from
`keyboard_texture` (M008).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from analysis.keyboard_texture import RESTATED, Figure, bar_cell, classify, diatonic_shift, signature
from common.constants_form import FIGURE_TIERS


@dataclass(frozen=True)
class MovementFigures:
    """One movement's bar-pair facts: each compared pair's tier, whether the pair before it restated, its shift (a
    restatement) and, for a pair that does not restate, whether the bar's figure sounded earlier in the movement and
    whether it kept the bar before's rhythm; plus every bar's cell."""
    tiers: tuple[str, ...]
    after_restated: tuple[bool | None, ...]
    shifts: tuple[int, ...]
    recurs: tuple[bool, ...]
    rhythm_kept: tuple[bool, ...]
    cells: tuple[tuple[Fraction, ...], ...]


def movement_figures(*, bars: dict[int, Figure], bar_length: Fraction) -> MovementFigures:
    """The movement's facts (above), bars read in order; a pair is compared only between consecutive notated bars
    of two or more onsets each."""
    tiers: list[str] = []
    after: list[bool | None] = []
    shifts: list[int] = []
    recurs: list[bool] = []
    kept: list[bool] = []
    cells: list[tuple[Fraction, ...]] = []
    seen: set[tuple[tuple[Fraction, ...], tuple[int, ...]]] = set()
    last_tier: dict[int, str] = {}
    for bar in sorted(bars):
        fig: Figure = bars[bar]
        cell: tuple[Fraction, ...] | None = bar_cell(figure=fig, bar_length=bar_length)
        if cell is not None:
            cells.append(cell)
        prev: Figure | None = bars.get(bar - 1)
        if len(fig) >= 2 and prev is not None and len(prev) >= 2:
            tier: str = classify(prev=prev, cur=fig)
            tiers.append(tier)
            before: str | None = last_tier.get(bar - 1)
            after.append(None if before is None else before in RESTATED)
            last_tier[bar] = tier
            if tier in RESTATED:
                shifts.append(diatonic_shift(semitones=fig[0][1] - prev[0][1]))
            else:
                recurs.append(signature(fig) in seen)
                kept.append(tier == "rhythm")
        if len(fig) >= 2:
            seen.add(signature(fig))
    return MovementFigures(tiers=tuple(tiers), after_restated=tuple(after), shifts=tuple(shifts),
                           recurs=tuple(recurs), rhythm_kept=tuple(kept), cells=tuple(cells))


def figure_table(movements: list[MovementFigures]) -> dict[str, object]:
    """One metre's mined table: the bar-pair tiers, the restatement chain (restated after a restatement / after
    anything else), the shifts in diatonic steps, how a non-restating bar's figure recurs and keeps its rhythm, and
    every downbeat-opening dyadic bar cell with its count (commonest first)."""
    assert movements, "no movement in this metre: nothing to mine"
    tiers: Counter[str] = Counter(t for m in movements for t in m.tiers)
    chain: dict[str, dict[str, int]] = {}
    for key, flag in (("after_restated", True), ("after_other", False)):
        pairs: list[str] = [t for m in movements for t, a in zip(m.tiers, m.after_restated) if a is flag]
        chain[key] = {"n": len(pairs), "restated": sum(1 for t in pairs if t in RESTATED)}
    shifts: Counter[int] = Counter(s for m in movements for s in m.shifts)
    recurs: list[bool] = [r for m in movements for r in m.recurs]
    kept: list[bool] = [k for m in movements for k in m.rhythm_kept]
    cells: Counter[tuple[Fraction, ...]] = Counter(c for m in movements for c in m.cells)
    return {
        "movements": len(movements),
        "tiers": {t: tiers[t] for t in FIGURE_TIERS},
        "chain": chain,
        "shifts": {int(s): n for s, n in sorted(shifts.items())},
        "recur": {"n": len(recurs), "earlier": sum(recurs)},
        "rhythm_kept": {"n": len(kept), "kept": sum(kept)},
        "cells": [{"cell": [str(d) for d in c], "n": n}
                  for c, n in sorted(cells.items(), key=lambda kv: (-kv[1], kv[0]))],
    }


@dataclass(frozen=True)
class LowerPartBars:
    """One movement's left-hand facts: every bar's cell (downbeat-opening, dyadic), and for each pair of consecutive
    bars that both have one, whether the second keeps the first's rhythm."""
    cells: tuple[tuple[Fraction, ...], ...]
    kept: tuple[bool, ...]


def lower_part_bars(*, bars: dict[int, Figure], bar_length: Fraction) -> LowerPartBars:
    """The left hand's bar cells and their bar-to-bar persistence (the lower staff's bottom note per onset)."""
    cell_of: dict[int, tuple[Fraction, ...]] = {}
    for bar, fig in bars.items():
        cell: tuple[Fraction, ...] | None = bar_cell(figure=fig, bar_length=bar_length)
        if cell is not None:
            cell_of[bar] = cell
    kept: list[bool] = [cell_of[b] == cell_of[b - 1] for b in sorted(cell_of) if b - 1 in cell_of]
    return LowerPartBars(cells=tuple(cell_of[b] for b in sorted(cell_of)), kept=tuple(kept))


def lower_part_table(hands: list[LowerPartBars]) -> dict[str, object]:
    """One metre's left-hand table: how often a bar keeps the bar before's rhythm, and every cell with its count."""
    assert hands, "no movement in this metre: nothing to mine"
    kept: list[bool] = [k for h in hands for k in h.kept]
    cells: Counter[tuple[Fraction, ...]] = Counter(c for h in hands for c in h.cells)
    return {
        "kept": {"n": len(kept), "kept": sum(kept)},
        "cells": [{"cell": [str(d) for d in c], "n": n}
                  for c, n in sorted(cells.items(), key=lambda kv: (-kv[1], kv[0]))],
    }
