"""The phrase plan's last per-bar FIGURE draws, in their order: the returns restating their sources' figures (P2,
`planner.phrase_material.restate_figures`), then the two-tune topics over the figuration spans, each return carrying its
source's topics whole (scarlatti_two_tunes.md S5.1, S15, `planner.two_tune_plan.draw_two_tunes`) for a surface whose right hand is the
head-derived line (`sequence_head`) -- one call, so the spine (`composition_model.periodic`) reads one decision. Each
draw keeps its own seeded stream (A005).
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec
from common.domain_figure_plan import FIGURE_RESTATE, INTERRUPTED_HEAD, METRIC_FEINT_HEAD, ORNAMENTED_HEAD, THINNED_HEAD, FigurePlan
from common.domain_metric_grouping import MetricGrouping
from common.domain_presence import PRESENCE_CAUSE_INTERRUPTION, PresenceRest
from planner.binary_phrases import PhrasePlan
from planner.phrase_thinning import thin_return
from planner.phrase_turns import return_turn_allowed, returning_turns
from planner.phrase_metric_feint import return_feint, return_site
from planner.phrase_material import bar_pairs, restate_figures
from planner.two_tune_load import load_two_tunes
from planner.two_tune_plan import draw_two_tunes
from tracer import Tracer

_TWO_TUNE_DEPLOYMENT: str = "sequence_head"          # the right hand the two-tune fill extends (surface.melody_fill)


def restated_figures(*, plan: FigurePlan, phrases: PhrasePlan, figurations: Sequence[FigurationSpec],
                     slice_name: str, metre: tuple[int, int], deployment: str, seed: int, lead_part: int, bass_part: int, metric_feint: bool, ornamentation: str,
                     tempo_bpm: int, turn_min_attack_ms: int | None,
                     tracer: Tracer) -> tuple[FigurePlan, tuple[PresenceRest, ...], tuple[MetricGrouping, ...]]:
    """*plan* with its returns restated and, under the `sequence_head` right hand, its two-tune topics (traced)."""
    pairs: tuple[tuple[int, int], ...] = bar_pairs(phrases)
    plan = restate_figures(plan=plan, pairs=pairs)
    if deployment not in (_TWO_TUNE_DEPLOYMENT, INTERRUPTED_HEAD, METRIC_FEINT_HEAD, ORNAMENTED_HEAD, THINNED_HEAD):
        return plan, (), ()
    spans: tuple[tuple[int, int], ...] = tuple((fg.start_bar - 1, fg.bars) for fg in figurations)
    returns: frozenset[int] = frozenset(t for t, _s in pairs)
    tracer.trace_decision("L1 Two-tune spans: " + " ".join(
        f"{f + 1}-{f + n}{'R' if returns & set(range(f, f + n)) else ''}" for f, n in spans))
    plan = draw_two_tunes(plan=plan, spans=spans, pairs=pairs, table=load_two_tunes(slice_name=slice_name),
                          metre=metre, seed=seed)
    tracer.trace_decision("L1 Two tunes: " + (" ".join(
        f"{b + 1}:{t.rule}{'*' if t.start else ''}{'' if t.restate is None else f'~{t.restate:+d}'}"
        for b, t in enumerate(plan.two_tunes) if t is not None) or "none"))
    rests = _interrupt_return(plan=plan, spans=spans, returns=returns, part=lead_part, tracer=tracer) \
        if deployment == INTERRUPTED_HEAD else ()
    groups = return_feint(plan=plan, spans=spans, returns=returns, part=lead_part, tracer=tracer) \
        if (metric_feint or deployment == METRIC_FEINT_HEAD) and metre == (3, 8) else ()
    if deployment == ORNAMENTED_HEAD and metre == (3, 8):
        site = return_site(plan=plan, spans=spans, returns=returns)
        if site is not None and return_turn_allowed(
                plan=plan, bar=site, tempo_bpm=tempo_bpm, minimum_ms=turn_min_attack_ms):
            tracer.trace_decision(f"L1 Returning turn: initial attack of bar {site + 1}")
            plan = replace(plan, turn_bars=(site,))
    if deployment == THINNED_HEAD and metre == (3, 8):
        site = return_site(plan=plan, spans=spans, returns=returns)
        plan, rests = thin_return(plan=plan, topic_start=site, spans=spans, part=bass_part, tracer=tracer)
    if ornamentation != "plain":
        plan = returning_turns(plan=plan, spans=spans, returns=returns, groupings=groups,
                               rate=ornamentation, tempo_bpm=tempo_bpm, minimum_ms=turn_min_attack_ms,
                               tracer=tracer)
    return plan, rests, groups


def _interrupt_return(*, plan: FigurePlan, spans: tuple[tuple[int, int], ...],
                      returns: frozenset[int], part: int, tracer: Tracer) -> tuple[PresenceRest, ...]:
    """Audition one break at the last eligible return, before its ordinary figure resumes."""
    eligible: list[tuple[int, Fraction, Fraction]] = []
    for start, length in spans:
        for bar in range(start + 1, start + length - 2):
            topic = plan.two_tunes[bar]
            if (bar not in returns or topic is None or topic.restate is None
                    or plan.two_tunes[bar + 1] is not None or plan.roles[bar + 1] == FIGURE_RESTATE
                    or len(plan.lower_cells[bar]) != 1 or (plan.grips is not None and plan.grips.upper[bar])):
                continue
            cell = plan.cells[bar]
            length = sum(cell, Fraction(0))
            midpoint = length / 2
            if midpoint in {sum(cell[:k], Fraction(0)) for k in range(1, len(cell))}:
                eligible.append((bar, midpoint, length))
    if not eligible:
        return ()
    bar, release, length = eligible[-1]
    tracer.trace_decision(f"L1 Return interruption: bar {bar + 1} releases at {release}; returns at bar {bar + 2}")
    return (PresenceRest(part, bar * length + release, (bar + 1) * length, PRESENCE_CAUSE_INTERRUPTION),)
