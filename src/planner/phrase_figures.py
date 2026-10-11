"""The phrase plan's last per-bar FIGURE draws, in their order: the returns restating their sources' figures (P2,
`planner.phrase_material.restate_figures`), then the two-tune topics over the figuration spans, each return carrying its
source's topics whole (scarlatti_two_tunes.md S5.1, S15, `planner.two_tune_plan.draw_two_tunes`) for a surface whose right hand is the
head-derived line (`sequence_head`) -- one call, so the spine (`composition_model.periodic`) reads one decision. Each
draw keeps its own seeded stream (A005).
"""
from __future__ import annotations

from collections.abc import Sequence

from common.domain import FigurationSpec
from common.domain_figure_plan import FigurePlan
from planner.binary_phrases import PhrasePlan
from planner.phrase_material import bar_pairs, restate_figures
from planner.two_tune_load import load_two_tunes
from planner.two_tune_plan import draw_two_tunes
from tracer import Tracer

_TWO_TUNE_DEPLOYMENT: str = "sequence_head"          # the right hand the two-tune fill extends (surface.melody_fill)


def restated_figures(*, plan: FigurePlan, phrases: PhrasePlan, figurations: Sequence[FigurationSpec],
                     slice_name: str, metre: tuple[int, int], deployment: str, seed: int, tracer: Tracer) -> FigurePlan:
    """*plan* with its returns restated and, under the `sequence_head` right hand, its two-tune topics (traced)."""
    pairs: tuple[tuple[int, int], ...] = bar_pairs(phrases)
    plan = restate_figures(plan=plan, pairs=pairs)
    if deployment != _TWO_TUNE_DEPLOYMENT:
        return plan
    spans: tuple[tuple[int, int], ...] = tuple((fg.start_bar - 1, fg.bars) for fg in figurations)
    returns: frozenset[int] = frozenset(t for t, _s in pairs)
    tracer.trace_decision("L1 Two-tune spans: " + " ".join(
        f"{f + 1}-{f + n}{'R' if returns & set(range(f, f + n)) else ''}" for f, n in spans))
    plan = draw_two_tunes(plan=plan, spans=spans, pairs=pairs, table=load_two_tunes(slice_name=slice_name),
                          metre=metre, seed=seed)
    tracer.trace_decision("L1 Two tunes: " + (" ".join(
        f"{b + 1}:{t.rule}{'*' if t.start else ''}{'' if t.restate is None else f'~{t.restate:+d}'}"
        for b, t in enumerate(plan.two_tunes) if t is not None) or "none"))
    return plan
