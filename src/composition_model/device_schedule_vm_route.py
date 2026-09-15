"""The recipe-driven-realizer routing seam for the device-schedule model (recipe_driven_realizer.md S9).

`render_body` renders each figuration span through the mined-grammar realizer (the VM). `brief.realizer`
(the one big knob, D016) once chose between it and the legacy figure engine; T10 excised that engine
(and `render_figuration` with it), so the route is VM-only and a brief without `realizer: vm` is
refused at its first span (`render_one_span`). This module owns the route, and with it WHICH slice's
mined figure overlay conditions the realised figures (`_overlay_path`), so the model stays small
(M008): it builds the VM `ResolvedPlan` from the frozen figurations (a deterministic re-derivation, no
new FigurationSpec field -- P4) and routes every span through `realize_span`, threading the seam carry
(`realizer.spun_carry.SpunCarry`) so a span's opening is vetoed against its predecessor's close
through the one parallel authority (L017).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import FigurationSpec, FormalPlan, Note, ResolvedBrief, Scoring
from realizer.spun_carry import SpunCarry as SpunSeamCarry
from realizer.realize_plan import ResolvedPlan, build_resolved_plan
from realizer.realize_recipe import MinedFigureRecipe
from device_schedule.device_schedule_grammar_attribution import (
    describes, overlay_path, read_attribution,
)
from realizer.realize_recipe_load import load_recipes
from realizer.realize_seam import SpanCarry
from realizer.realize_span import realize_span
from tracer import Tracer

_GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"
_BASE_RECIPES_PATH: Path = _GRAMMARS_DIR / "base_recipes.yaml"
_FIGURE_RECIPES_PATH: Path = _GRAMMARS_DIR / "figure_recipes.yaml"
# Keyed by the RESOLVED overlay path, not by slice: two slices that both fall back to the shared
# file share one entry, and the key names the file whose numbers are in the value.
_MINED_RECIPES_CACHE: "dict[str, dict[str, MinedFigureRecipe]]" = {}


def _overlay_path(*, schedule_type: str) -> Path:
    """Delegates to `device_schedule.device_schedule_grammar_attribution.overlay_path` -- ONE resolver shared
    with the refusal gate (A007), so the gate can never refuse one file while another renders."""
    return overlay_path(schedule_type=schedule_type)


def _mined_recipes(*, schedule_type: str, occasion: str,
                   borrowed: bool) -> "dict[str, MinedFigureRecipe]":
    """The mined figure recipes (base binding + this slice's overlay), loaded once per file.

    Asserts the overlay is ATTRIBUTED to this brief's OCCASION (#0292). This is a DATA error and
    it is UNREACHABLE if the brief-resolution gate holds -- which is exactly what makes it the
    right assert rather than a redundant one (D010: the guard detects what construction prevents).
    A borrow deliberately bypasses it; the borrow is recorded, not silent.

    The comparison is against the occasion rather than `brief.genre`, which is the preset
    FILENAME -- see `grammar_attribution.describes`.
    """
    path: Path = _overlay_path(schedule_type=schedule_type)
    if not borrowed:
        attribution = read_attribution(path)
        assert describes(attribution, slice_name=schedule_type or "preludes",
                         occasion=occasion), (
            f"the figure overlay {path.name} is attributed to "
            f"{'slice ' + attribution.slice_name + ' / occasion ' + attribution.genre if attribution else 'NOTHING (no meta: stamp)'}, "
            f"but this brief is occasion {occasion!r} (slice {schedule_type!r}). Composing on "
            f"another slice's numbers makes a piece LOOK mined when it is not (#0292). This "
            f"should have been refused at brief resolution -- reaching here means that gate "
            f"was bypassed."
        )
    key: str = str(path)
    if key not in _MINED_RECIPES_CACHE:
        _MINED_RECIPES_CACHE[key] = load_recipes(base_path=_BASE_RECIPES_PATH, mined_path=path)
    return _MINED_RECIPES_CACHE[key]


def resolved_plan(*, brief: ResolvedBrief, plan: FormalPlan) -> "ResolvedPlan | None":
    """The VM ResolvedPlan when brief.realizer=='vm', else None -- which `render_one_span`
    refuses, because the legacy engine a None once routed to is excised (T10)."""
    if brief.realizer != "vm":
        return None
    return build_resolved_plan(
        figurations=tuple(plan.figurations),
        recipes=_mined_recipes(schedule_type=brief.schedule_type, occasion=brief.occasion,
                               borrowed=bool(brief.borrow_mine)),
        base_subdivision=brief.base_subdivision,
    )


def render_one_span(
    *, fg: FigurationSpec, brief: ResolvedBrief, plan: FormalPlan, scoring: Scoring,
    bar_length: Fraction, resolved: "ResolvedPlan | None", carry: SpanCarry,
    spun_carry: SpunSeamCarry, tracer: Tracer,
) -> tuple[list[Note], SpanCarry]:
    """Render one span through the VM. The budget figure engine is excised (T10), so the route is
    VM-ONLY: every figuration span is a pedal or spun family that `vm_figure_bars` claims, and a
    span with no `SpanRecipe` is a REFUSAL, not a silent fall-through (S3.1) -- a device_schedule
    genre composes only under `realizer: vm`.

    ``spun_carry`` threads the previous span's closing notes per voice into `realize_span`, so a
    spun span's opening bar is parallel-vetoed against its predecessor (finding 0177, L017)."""
    assert resolved is not None, (
        f"device_schedule span at bar {fg.start_bar} reached the render route with no resolved VM "
        f"plan: the budget figure engine is excised (T10), so device_schedule composes only under "
        f"realizer: vm (brief.realizer is {brief.realizer!r})."
    )
    span_recipe = resolved.span_recipes.get(fg.start_bar)
    assert span_recipe is not None, (
        f"device_schedule span at bar {fg.start_bar} (figure_family {fg.figure_family!r}) has no VM "
        f"SpanRecipe: after the excision every figuration span must be VM-eligible. "
        f"vm_figure_bars claims the pedal family and the spun families; a span outside them cannot "
        f"render (the cadence close is a CadenceSpec, not a FigurationSpec, so it never reaches here)."
    )
    return realize_span(
        spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=brief.metre,
        harmonic_grid=plan.harmonic_grid, carry=carry, spun_carry=spun_carry, tracer=tracer,
    )
