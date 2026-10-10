"""The phrase plan's MATERIAL, P2 (scarlatti_phrase_design.md S2.2): a RETURN restates its source phrase.

`planner.binary_phrases` decides which phrase returns which; this module writes that into the two plans the surface
reads, so the surface draws nothing (A005):

- the FIGURE plan (`common.domain_figure_plan.FigurePlan`) and its GRIP plan: every bar of the return takes its source
  bar's role, rhythm cells, shift and grips. The return's first bar STATES (a span's first bar has no bar before it
  to restate, so the surface states it anyway), and the bar after it -- its close's stamp, which the surface never
  reads -- no longer restates a bar that changed;
- the HARMONY: a return whose music is one figuration span, restating a source that is one span of the same length,
  takes the source's root-degree progression -- the degrees, so a return in another key sounds its source transposed.

The surface realises the rest from the same plan: the same figures and harmony over the return's own key, register
and cadence, so the restatement keeps most of its source and moves where its key or its close differ -- the experts'
returns keep a median 77% of their source's points.
"""
from __future__ import annotations

from dataclasses import replace

from common.domain import FigurationSpec
from common.domain_figure_plan import FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from planner.binary_phrases import PhrasePlan

_GRIP_ROWS: tuple[str, ...] = ("upper", "lower", "upper_class", "lower_u", "lower_keep", "lower_restrike")


def bar_pairs(plan: PhrasePlan) -> tuple[tuple[int, int], ...]:
    """(target bar, source bar), 0-based piece bars, for every bar of every return."""
    pairs: list[tuple[int, int]] = []
    for p in plan.phrases:
        if p.source is None:
            continue
        s = plan.phrases[p.source]
        assert p.last - p.first == s.last - s.first, (
            f"the return at bars {p.first}-{p.last} restates bars {s.first}-{s.last}: a return keeps its source's "
            f"length (planner.binary_phrases)")
        pairs.extend((p.first - 1 + k, s.first - 1 + k) for k in range(p.last - p.first + 1))
    return tuple(pairs)


def restate_figures(*, plan: FigurePlan, pairs: tuple[tuple[int, int], ...]) -> FigurePlan:
    """*plan* with every target bar of *pairs* taking its source bar's figure and grips (module docstring)."""
    if not pairs:
        return plan
    roles, cells, shifts, lower = list(plan.roles), list(plan.cells), list(plan.shifts), list(plan.lower_cells)
    arps: list[bool] = list(plan.arpeggios)
    targets: set[int] = {t for t, _s in pairs}
    for t, s in pairs:
        roles[t], cells[t], shifts[t], lower[t] = plan.roles[s], plan.cells[s], plan.shifts[s], plan.lower_cells[s]
        if arps:
            arps[t] = plan.arpeggios[s]
    for b in range(1, len(roles)):
        opens: bool = b in targets and b - 1 not in targets       # a return's first bar
        if roles[b] == FIGURE_RESTATE and (opens or cells[b] != cells[b - 1]):
            roles[b], shifts[b] = FIGURE_STATE, 0
    grips = plan.grips
    if grips is not None:
        rows = {name: list(getattr(grips, name)) for name in _GRIP_ROWS}
        for t, s in pairs:
            for name in _GRIP_ROWS:
                rows[name][t] = getattr(grips, name)[s]
        grips = replace(grips, **{name: tuple(v) for name, v in rows.items()})
    return replace(plan, roles=tuple(roles), cells=tuple(cells), shifts=tuple(shifts), lower_cells=tuple(lower),
                   grips=grips, arpeggios=tuple(arps))


def restated_progressions(*, plan: PhrasePlan, figurations: list[FigurationSpec]) -> dict[int, tuple[int, ...]]:
    """start bar -> progression for every return whose music is exactly one span, restating a source that is exactly
    one span of the same length."""
    by_range = {(f.start_bar, f.start_bar + f.bars - 1): f for f in figurations}
    out: dict[int, tuple[int, ...]] = {}
    for p in plan.phrases:
        if p.source is None:
            continue
        s = plan.phrases[p.source]
        target, source = by_range.get((p.first, p.last)), by_range.get((s.first, s.last))
        if target is not None and source is not None:
            out[target.start_bar] = source.progression
    return out
