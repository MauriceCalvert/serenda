"""The SECTIONAL Form's section PLANS (docs/Tier3_Design/toccata.md S6d.2 items 5-6, S6h.3), stamped on their spans:

- **The opening** (T1, unchanged): its struck support (`planner.support_plan`) and inner parts (`with_inner`), in the
  home key; the sweep's LANDING TARGET is its first strike's bass (a landing into the bass, S6d.2 item 6).
- **The body** (`composition_model.sectional_chordal.plan_body`): ONE chordal plan across every key area, stamped on
  each chordal span.
- **The approach** (`composition_model.sectional_chordal.plan_approach`): a struck support whose parts start where the
  body's end, its runner at the approach's value.

Split out of `composition_model.sectional_plan` at the M008 gate.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import (FIGURE_FAMILY_CHORDAL, FIGURE_FAMILY_SEQUENCE, FIGURE_FAMILY_STRUCK_SUPPORT,
                              FIGURE_FAMILY_SWEEP)
from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan
from common.domain_sequence import SequencePlan
from common.domain_support import SupportPlan
from common.domain_sweep import LANDING_BASS, SweepPlan
from common.section_parts import SectionParts
from composition_model.sectional_chordal import BassWindow, bass_window, plan_approach, plan_body
from composition_model.sectional_inner import with_inner
from composition_model.sectional_layout import Layout
from planner.sequence_plan import plan_sequence_body
from planner.support_plan import plan_support
from theory.harmony import parse_key
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


def _opening(*, layout: Layout, roles: SectionParts, grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring,
             window: BassWindow, bar: Fraction, tracer: Tracer) -> SupportPlan:
    """The Adagio opening's support and inner parts, as T1 built them."""
    plan: SupportPlan = plan_support(
        draw=layout.opening, grid=grid, start_bar=layout.sweep.bars + 1, bar=bar, bass_floor=window.floor,
        bass_ceiling=window.ceiling, reach=window.reach,
        max_simultaneous=scoring.voice_capability(roles.foundation).max_simultaneous,
        tonic_pc=parse_key(brief.home_key)[0], with_members=not roles.inner)
    return with_inner(plan=plan, roles=roles, grid=grid, brief=brief, scoring=scoring,
                      end=(layout.body_start - 1) * bar, bar=bar, key=brief.home_key, tracer=tracer)


def stamp_plans(*, specs: list[FigurationSpec], layout: Layout, groups: tuple[int, ...], roles: SectionParts,
                grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring,
                tracer: Tracer = NULL_TRACER) -> list[FigurationSpec]:
    """*specs* with each family's plan (module docstring)."""
    assert layout.sweep.landing == LANDING_BASS, (
        f"sweep {layout.sweep.witness}: T1 lands in the bass only (planner.opening_draw); a {layout.sweep.landing} "
        f"landing needs a two-hand chord")
    bar: Fraction = bar_length(metre=brief.metre)
    window: BassWindow = bass_window(scoring=scoring, roles=roles)
    opening: SupportPlan = _opening(layout=layout, roles=roles, grid=grid, brief=brief, scoring=scoring,
                                    window=window, bar=bar, tracer=tracer)
    body: ChordalPlan | SequencePlan = (
        plan_sequence_body(row=layout.sequence, links=layout.links, start_bar=layout.body_start, roles=roles,
                           brief=brief, scoring=scoring, tracer=tracer) if layout.sequence is not None
        else plan_body(layout=layout, roles=roles, grid=grid, brief=brief, scoring=scoring, opening=opening,
                       window=window, tracer=tracer))
    approach: SupportPlan | None = None if layout.approach is None else plan_approach(
        layout=layout, roles=roles, grid=grid, brief=brief, scoring=scoring, body=body, window=window, tracer=tracer)
    target: int = opening.strikes[0].bass
    tracer.trace_decision(f"L2s the sweep lands {layout.sweep.landing} on {target} ({layout.sweep.landing_witness})")
    out: list[FigurationSpec] = []
    for f in specs:
        if f.figure_family == FIGURE_FAMILY_SWEEP:
            out.append(replace(f, sweep=SweepPlan(draw=layout.sweep, groups=groups, target=target)))
        elif f.figure_family == FIGURE_FAMILY_CHORDAL:
            out.append(replace(f, chordal=body))
        elif f.figure_family == FIGURE_FAMILY_SEQUENCE:
            out.append(replace(f, sequence=body))
        else:
            assert f.figure_family == FIGURE_FAMILY_STRUCK_SUPPORT, f"no plan for the {f.figure_family} span"
            out.append(replace(f, support=opening if f.start_bar == layout.sweep.bars + 1 else approach))
    return out
