"""The build_sections glue: resolve + draw + deploy + grid (doc SS6, build step 9).

Runs once in the planner (A005): resolve the grammar leaf, draw the Plan off the
injected content_rng, deploy the FigurationSpec spans, validate the figuration
invariants, and build the harmonic grid over them -- the exact PlanSections shape
a figuration model returns. The single-key ThroughComposed leaves draw no
away-pole, so ``_NO_AWAY`` is empty (never picked).
"""
from baroque_grammar.cell_vocab_mined import mined_cells
from baroque_grammar.planner_draw import draw_plan
from baroque_grammar.prelude_tree import registry
from baroque_grammar.resolve import resolve
from common.domain import CadenceSpec, HarmonicGrid
from composition_model.base import PlanSections
from composition_model.grammar_deploy.verb_deploy import deploy_specs
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_NO_AWAY: tuple[str, ...] = ()


def deploy_sections(
    *, leaf_id: str, home_key: str, seed: int, metre: tuple[int, int],
    cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int,
    content_rng: RngSource, tracer: Tracer = NULL_TRACER,
) -> PlanSections:
    """Resolve + draw + deploy the grammar leaf into a validated PlanSections."""
    ground = resolve(registry=registry(), leaf_id=leaf_id)
    plan = draw_plan(
        ground=ground, cells=mined_cells(), rng=content_rng, seed=seed,
        home_keys=(home_key,), away_poles=_NO_AWAY)
    body_end: int = total_bars - cadences[-1].bars
    specs = deploy_specs(ground=ground, plan=plan, body_end=body_end)
    validate_figuration_invariants(
        figurations=specs, cadences=cadences, total_bars=total_bars)
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
        total_bars=total_bars, metre=metre, figurations=specs, tracer=tracer)
    return PlanSections(
        entries=[], episodes=[], figurations=specs, harmonic_grid=grid)
