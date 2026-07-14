"""The build_sections glue: resolve + generate cell + draw + modulating grid (SS6, step 9).

Runs once in the planner (A005): resolve the grammar leaf, GENERATE the invariant
cell via the subject generator (LAW: subjects come from the subject generator, not
a raw mined opening), settle the home/away/picardy draw around it, deploy the spans
+ the home->away->home key journey from one sized phase list, validate, and build
the harmonic grid over that journey (so the grid modulates at the phase seams). A
single-key journey (ThroughComposed) leaves the grid unmodulated.
"""
from baroque_grammar.ground_grammar import GroundGrammar
from baroque_grammar.planner_draw import draw_plan
from baroque_grammar.prelude_tree import registry
from baroque_grammar.resolve import resolve
from common.domain import CadenceSpec, HarmonicGrid, ResolvedBrief
from composition_model.base import PlanSections
from composition_model.grammar_deploy.away_poles import away_poles_for
from composition_model.grammar_deploy.subject_cell import generate_subject_cell
from composition_model.grammar_deploy.verb_deploy import deploy
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_AWAY = "away_pole"
_MINOR = "minor"


def _away_poles(*, ground: GroundGrammar, home_key: str, mode: str) -> tuple[str, ...]:
    if _AWAY not in ground.seed_surface:
        return ()
    return away_poles_for(home_key=home_key, mode=mode)


def deploy_sections(
    *, brief: ResolvedBrief, leaf_id: str, cadences: list[CadenceSpec], total_bars: int,
    content_rng: RngSource, tracer: Tracer = NULL_TRACER,
) -> PlanSections:
    """Resolve + generate the cell + draw + deploy the grammar leaf into a PlanSections."""
    ground = resolve(registry=registry(), leaf_id=leaf_id)
    cell = generate_subject_cell(brief=brief, rng=content_rng)
    mode = _MINOR if brief.mode == _MINOR else "major"
    plan = draw_plan(
        ground=ground, cell=cell, rng=content_rng, seed=brief.seed,
        home_keys=(brief.home_key,),
        away_poles=_away_poles(ground=ground, home_key=brief.home_key, mode=mode))
    body_end: int = total_bars - cadences[-1].bars
    specs, journey = deploy(ground=ground, plan=plan, body_end=body_end)
    validate_figuration_invariants(
        figurations=specs, cadences=cadences, total_bars=total_bars)
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=journey, cadences=cadences, entries=[], episodes=[],
        total_bars=total_bars, metre=brief.metre, figurations=specs, tracer=tracer)
    return PlanSections(
        entries=[], episodes=[], figurations=specs, harmonic_grid=grid)
