"""The recipe-driven-realizer routing seam for the device-schedule model (recipe_driven_realizer.md S9).

`render_body` renders each figuration span through EITHER the legacy figure engine OR the mined-grammar
realizer, chosen by `brief.realizer` (the one big knob, D016). This module owns that choice so the
model stays small (M008): it builds the VM `ResolvedPlan` from the frozen figurations (a deterministic
re-derivation, no new FigurationSpec field -- P4) and routes each VM-eligible span through
`realize_span`, threading the seam carry. Every other span stays byte-for-byte on `render_figuration`.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from common.domain import FigurationSpec, FormalPlan, Note, ResolvedBrief, Scoring
from figuration.figuration_renderer import render_figuration
from realizer.realize_plan import ResolvedPlan, build_resolved_plan
from realizer.realize_recipe import MinedFigureRecipe
from realizer.realize_recipe_load import load_recipes
from realizer.realize_seam import SpanCarry, empty_carry
from realizer.realize_span import realize_span
from tracer import Tracer

_GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"
_BASE_RECIPES_PATH: Path = _GRAMMARS_DIR / "base_recipes.yaml"
_FIGURE_RECIPES_PATH: Path = _GRAMMARS_DIR / "figure_recipes.yaml"
_MINED_RECIPES_CACHE: "dict[str, MinedFigureRecipe] | None" = None


def _mined_recipes() -> "dict[str, MinedFigureRecipe]":
    """The mined figure recipes (base binding + mined overlay), loaded once per process."""
    global _MINED_RECIPES_CACHE
    if _MINED_RECIPES_CACHE is None:
        _MINED_RECIPES_CACHE = load_recipes(base_path=_BASE_RECIPES_PATH, mined_path=_FIGURE_RECIPES_PATH)
    return _MINED_RECIPES_CACHE


def resolved_plan(*, brief: ResolvedBrief, plan: FormalPlan) -> "ResolvedPlan | None":
    """The VM ResolvedPlan when brief.realizer=='vm' (else None -> every span stays legacy)."""
    if brief.realizer != "vm":
        return None
    return build_resolved_plan(
        figurations=tuple(plan.figurations), recipes=_mined_recipes(),
        base_subdivision=brief.base_subdivision,
    )


def render_one_span(
    *, fg: FigurationSpec, brief: ResolvedBrief, plan: FormalPlan, scoring: Scoring,
    bar_length: Fraction, resolved: "ResolvedPlan | None", carry: SpanCarry, tracer: Tracer,
) -> tuple[list[Note], SpanCarry]:
    """Render one span: the realizer when a SpanRecipe covers it (realizer=='vm'), else the legacy
    engine. A legacy span resets the carry (the next VM span vetoes only against a VM predecessor)."""
    span_recipe = None if resolved is None else resolved.span_recipes.get(fg.start_bar)
    if span_recipe is not None:
        return realize_span(
            spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=brief.metre,
            harmonic_grid=plan.harmonic_grid, carry=carry, tracer=tracer,
        )
    family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
    span_notes = render_figuration(
        spec=fg, scoring=scoring, bar_length=bar_length, metre=brief.metre,
        harmonic_grid=plan.harmonic_grid, figure_family=family, tracer=tracer,
    )
    return span_notes, empty_carry()
