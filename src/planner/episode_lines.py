"""The plan-time EPISODE stage: a block-path plan's episodes realised and stored as its doors (M3a,
output/nvoice_parts/m3/design.md S3.2).

`plan_episode_lines` runs right after the spun line plan (`driver.compose`; the plan mirror's `episode_lines` stage).
It calls the one loop (`planner.episode_cascades`) and maps each realised episode to its door
(`common.domain_episode_line.EpisodeLine`), one to one with `plan.episodes` by start bar.

THE GUARD. A WOVEN plan carries episodes too (`plan_episodes` is unconditional), but its weave lays them itself, so
the two-voice cascade must never run on it: the stage reads the same switch the body render reads (`is_woven`, on
the same drawn pair). A plan with no episode (the spun Forms, the canons) is returned unchanged as well.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import FormalPlan, GeneratedSubjectPair, ResolvedBrief, Scoring
from common.domain_episode_line import EpisodeLine
from composition_model.base import CompositionModel
from composition_model.woven import is_woven
from planner.episode_cascades import EpisodeG, episode_cascades
from theory.metre import bar_length
from tracer import Tracer


def _door(g: EpisodeG, bl: Fraction) -> EpisodeLine:
    """The realised episode as its door, its window asserted to be the spec's own."""
    ctx = g.cascade.ctx
    assert ctx.episode_onset == (g.spec.start_bar - 1) * bl + g.spec.start_offset and ctx.episode_end == (
        g.spec.start_bar - 1 + g.spec.bars) * bl, (
        f"episode at bar {g.spec.start_bar}: the cascade's window [{ctx.episode_onset}, {ctx.episode_end}) is not "
        f"its spec's")
    return EpisodeLine(start_bar=g.spec.start_bar, onset=ctx.episode_onset, end=ctx.episode_end, notes=g.notes,
                       tail_span=g.cascade.tail_span, seams=g.seams, trace=g.recording.decision_lines())


def plan_episode_lines(*, plan: FormalPlan, scoring: Scoring, brief: ResolvedBrief,
                       pair: GeneratedSubjectPair | None, model: CompositionModel, tracer: Tracer) -> FormalPlan:
    """*plan* with every episode realised into `episode_lines`, or *plan* itself when it is woven or has none."""
    if is_woven(brief=brief, pair=pair) or not plan.episodes:
        return plan
    assert not plan.episode_lines, (
        f"the plan already carries {len(plan.episode_lines)} realised episodes: the stage runs once per compose")
    starts: list[int] = sorted(e.start_bar for e in plan.episodes)
    assert len(set(starts)) == len(starts), (
        f"two episodes share a start bar ({starts}): the doors match the episodes one to one by start bar")
    realised: tuple[EpisodeG, ...] = episode_cascades(
        plan=plan, scoring=scoring, brief=brief, pair=pair, model=model, tracer=tracer)
    assert [g.spec.start_bar for g in realised] == starts, (
        f"the stage realised episodes at bars {[g.spec.start_bar for g in realised]}, the plan has {starts}")
    bl: Fraction = bar_length(metre=brief.metre)
    return replace(plan, episode_lines=tuple(_door(g, bl) for g in realised))
