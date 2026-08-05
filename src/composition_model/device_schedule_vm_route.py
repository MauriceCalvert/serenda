"""The recipe-driven-realizer routing seam for the device-schedule model (recipe_driven_realizer.md S9).

`render_body` renders each figuration span through EITHER the legacy figure engine OR the mined-grammar
realizer, chosen by `brief.realizer` (the one big knob, D016). This module owns that choice, and with
it WHICH slice's mined figure overlay conditions the realised figures (`_overlay_path`), so the
model stays small (M008): it builds the VM `ResolvedPlan` from the frozen figurations (a deterministic
re-derivation, no new FigurationSpec field -- P4) and routes each VM-eligible span through
`realize_span`, threading the seam carry. Every other span stays on `render_figuration` -- which now
takes a seam carry of its own (`figuration.figuration_spun_carry.SpunCarry`), so BOTH routes veto a
span's opening against its predecessor's close through the one parallel authority (L017).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import FigurationSpec, FormalPlan, Note, ResolvedBrief, Scoring
from figuration.figuration_renderer import render_figuration
from figuration.figuration_spun_carry import SpunCarry as SpunSeamCarry
from realizer.realize_plan import ResolvedPlan, build_resolved_plan
from realizer.realize_recipe import MinedFigureRecipe
from realizer.realize_recipe_load import load_recipes
from realizer.realize_seam import SpanCarry, empty_carry
from realizer.realize_span import realize_span
from tracer import Tracer

_GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"
_BASE_RECIPES_PATH: Path = _GRAMMARS_DIR / "base_recipes.yaml"
_FIGURE_RECIPES_PATH: Path = _GRAMMARS_DIR / "figure_recipes.yaml"
# Keyed by the RESOLVED overlay path, not by slice: two slices that both fall back to the shared
# file share one entry, and the key names the file whose numbers are in the value.
_MINED_RECIPES_CACHE: "dict[str, dict[str, MinedFigureRecipe]]" = {}


def _overlay_path(*, schedule_type: str) -> Path:
    """WHICH mined overlay conditions this slice's figures: its own, else the shared fallback.

    The same per-slice contract as ``span_bars`` (device_schedule_geometry.span_bars_of): a slice
    that has been figure-mined states the overlay in its own grammar and it wins; a slice that has
    not keeps the shared ``figure_recipes.yaml`` and composes exactly as before. The shared file is
    NOT authored -- it is the wtc_prelude workset's mine -- so this is not base-vs-override but
    this-slice's-measurement vs another-slice's, which is why a slice's `figures:` replaces it
    ENTIRE rather than per figure (mixing two slices inside one piece is the collision the
    five-way classifier was deleted for). A slice with no grammar file at all (schedule_type "")
    also takes the shared file: every non-device_schedule genre is inert here anyway.
    """
    if not schedule_type:
        return _FIGURE_RECIPES_PATH
    slice_path: Path = _GRAMMARS_DIR / f"{schedule_type}.yaml"
    assert slice_path.is_file(), (
        f"device-schedule grammar not found: {slice_path} (schedule_type={schedule_type!r}); "
        f"known: {sorted(p.stem for p in _GRAMMARS_DIR.glob('*.yaml'))}")
    data = yaml.safe_load(slice_path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{slice_path}: top level must be a mapping"
    return slice_path if "figures" in data else _FIGURE_RECIPES_PATH


def _mined_recipes(*, schedule_type: str) -> "dict[str, MinedFigureRecipe]":
    """The mined figure recipes (base binding + this slice's overlay), loaded once per file."""
    path: Path = _overlay_path(schedule_type=schedule_type)
    key: str = str(path)
    if key not in _MINED_RECIPES_CACHE:
        _MINED_RECIPES_CACHE[key] = load_recipes(base_path=_BASE_RECIPES_PATH, mined_path=path)
    return _MINED_RECIPES_CACHE[key]


def resolved_plan(*, brief: ResolvedBrief, plan: FormalPlan) -> "ResolvedPlan | None":
    """The VM ResolvedPlan when brief.realizer=='vm' (else None -> every span stays legacy)."""
    if brief.realizer != "vm":
        return None
    return build_resolved_plan(
        figurations=tuple(plan.figurations),
        recipes=_mined_recipes(schedule_type=brief.schedule_type),
        base_subdivision=brief.base_subdivision,
    )


def render_one_span(
    *, fg: FigurationSpec, brief: ResolvedBrief, plan: FormalPlan, scoring: Scoring,
    bar_length: Fraction, resolved: "ResolvedPlan | None", carry: SpanCarry,
    spun_carry: SpunSeamCarry, tracer: Tracer,
) -> tuple[list[Note], SpanCarry]:
    """Render one span: the realizer when a SpanRecipe covers it (realizer=='vm'), else the legacy
    engine. A legacy span resets the VM carry (the next VM span vetoes only against a VM predecessor).

    ``spun_carry`` is the legacy route's own seam context -- the previous span's closing notes per
    voice -- so a spun span's opening bar is parallel-vetoed against its predecessor (finding 0177),
    the same seam contract the VM route gets from ``SpanCarry`` (L017)."""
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
        spun_carry=spun_carry,
    )
    return span_notes, empty_carry()
