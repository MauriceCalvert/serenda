"""The recipe-driven-realizer routing seam for the spun-path Forms (recipe_driven_realizer.md S9).

Every figuration span of `device_schedule` and `prelude_arch` renders through the mined-grammar
realizer (the VM). `brief.realizer` (the one big knob, D016) once chose between it and the legacy
figure engine; T10 excised that engine (and `render_figuration` with it), so the route is VM-only
and a brief without `realizer: vm` is refused here (`resolved_plan`). This module owns the route,
and with it WHICH slice's mined figure overlay conditions the realised figures (`_overlay_path`), so
the models stay small (M008): it builds the VM `ResolvedPlan` from the frozen figurations (a
deterministic re-derivation, no new FigurationSpec field -- P4). The spans themselves render in
`realizer.span_render_loop`, which threads the one seam carry through `realize_span`.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from common.constants import REALIZER_VM
from common.constants_figuration import FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, FormalPlan, ResolvedBrief, Scoring
from realizer.realize_plan import ResolvedPlan, build_resolved_plan
from realizer.realize_recipe import MinedFigureRecipe
from device_schedule.device_schedule_grammar_attribution import (
    describes, overlay_path, read_attribution,
)
from realizer.realize_recipe_load import load_recipes
from planner.compact_gather import gather_bar_seats
from register.span_frame import texture_of
from theory.grid_harmony import slot_at
from realizer.realize_span import plan_pedal_notes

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


def resolved_plan(*, brief: ResolvedBrief, plan: FormalPlan) -> ResolvedPlan:
    """The VM ResolvedPlan over *plan*'s frozen figurations.

    `realizer: vm` is REQUIRED, and the requirement is not decorative (vm_migration.md S5.6b D2):
    the budget figure engine is excised (T10), so the VM is the only engine a figuration span can
    render through, and the declaration is what arms the unmined-genre refusal (#0292) at brief
    resolution. A Form that reached the render without it would compose on whatever overlay
    resolved, unasked."""
    assert brief.realizer == REALIZER_VM, (
        f"{brief.genre} composes only under `realizer: vm` (brief.realizer is {brief.realizer!r}). "
        f"The budget figure engine is excised (T10), so the VM is the only figure engine a "
        f"figuration span can render through -- and the declaration is what arms the #0292 "
        f"refusal at brief resolution. Set `realizer: vm` in data/genres/{brief.genre}.yaml."
    )
    return build_resolved_plan(
        figurations=tuple(plan.figurations),
        recipes=_mined_recipes(schedule_type=brief.schedule_type, occasion=brief.occasion,
                               borrowed=bool(brief.borrow_mine)),
        base_subdivision=brief.base_subdivision,
    )


def plan_vm_pedals(*, brief: ResolvedBrief, plan: FormalPlan, scoring: Scoring) -> FormalPlan:
    """Determine a register-planned VM's pedal material before solving the script."""
    if not brief.draws_register_frame or not any(
        spec.figure_family == FIGURE_FAMILY_PEDAL for spec in plan.figurations
    ):
        return plan
    resolved = resolved_plan(brief=brief, plan=plan)
    assert plan.harmonic_grid is not None, "The VM pedal plan requires its harmonic grid."
    def gather(spec: FigurationSpec) -> FigurationSpec:
        if not spec.summit_headroom:
            return spec
        roles = texture_of(spec=spec)
        slots = tuple(slot_at(grid=plan.harmonic_grid, onset=(bar - 1) * plan.bar_length)
                      for bar in range(spec.start_bar, spec.start_bar + spec.bars))
        return replace(spec, gather_seats=gather_bar_seats(
            slots=slots, key=spec.from_key, instrument=scoring.assignments[roles.runner],
            target=roles.runner_target, headroom=spec.summit_headroom))

    figurations = [
        replace(seated, pedal_notes=plan_pedal_notes(
            spec=seated, resolved=resolved, scoring=scoring, bar_length=plan.bar_length,
            metre=brief.metre, harmonic_grid=plan.harmonic_grid))
        if spec.figure_family == FIGURE_FAMILY_PEDAL else spec
        for spec in plan.figurations
        for seated in (gather(spec),)
    ]
    return replace(plan, figurations=figurations)
