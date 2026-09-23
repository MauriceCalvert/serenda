"""The carry-alongside resolved plan (recipe_driven_realizer.md S4.4).

`FigurationSpec` gains NO new field (rejects dual-source-of-truth, P4): the realizer join is by
`start_bar`. `build_resolved_plan` scans the frozen figuration spans and, for each span the
VM-eligibility policy marks, emits a `SpanRecipe` keyed by that span's `start_bar` (the exact
join `render_body` looks up). Phase 1 routed only the pedal-GATHER span (`figure_family=="pedal"`,
its upper voice running `F.arpeggio` over the held pedal); T9 claimed the body's spin families
too, and after T10 every figuration span is VM-eligible (`vm_figure_bars`) -- the close is a
CadenceSpec and never reaches here.

Implementation resolution (honest, vs S4.4's `blocks` signature): a device block expands into
one-OR-MANY FigurationSpecs (a trade/develop device splits), so a device-block-keyed SpanRecipe
would not match the sub-span `start_bar`s. We therefore build from the FIGURATIONS (whose
`start_bar`s ARE the join keys), not the device blocks -- correct where the design's blocks-join
is not. Multi-figure `expands` spread (S4.4) is a Phase-3 extension of `vm_figure_bars`.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import FigurationSpec
from realizer.realize_context import Locus
from realizer.realize_recipe import MinedFigureRecipe

_VM_PEDAL_FAMILY: str = "pedal"        # the gather span device_isa stamps (figure_family)
_PEDAL_RUNNER_FIGURE: str = "F.arpeggio"  # the pedal's single expands figure (base_recipes D.pedal)
# The spin families device_isa stamps on a BODY span. T9 claims them for the VM: the figure is
# `state_subject`, which delegates the WHOLE span to the relocated spun engine rather than
# realising per run (recipe_driven_realizer.md S5.6, D2). The VM owns the DISPATCH; the
# ear-tuned spun stack survives as a called primitive and is not re-derived.
_VM_SPUN_FAMILIES: frozenset[str] = frozenset(
    {"spun_gesture", "spun_dialogue", "spun_parallel", "spun_suspension", "spun_leapbass"})
STATE_SUBJECT: str = "state_subject"


@dataclass(frozen=True)
class SpanRecipe:
    start_bar: int                      # == FigurationSpec.start_bar (the join key)
    figure_bars: tuple[str, ...]          # one figure name per bar; len == spec.bars
    phrase_index: int                   # V001 span-stable position axis (cross-span variation)
    base_subdivision: int               # the genre grain (condition_currency, S6.4)


@dataclass(frozen=True)
class ResolvedPlan:
    span_recipes: dict[int, SpanRecipe]     # start_bar -> SpanRecipe (VM-eligible spans only)
    recipes: dict[str, MinedFigureRecipe]     # figure name -> mined recipe


def vm_figure_bars(*, spec: FigurationSpec) -> "tuple[str, ...] | None":
    """The per-bar figure assignment for a VM-eligible span, or None for a family the VM does not
    claim (which the VM-only route then refuses, `device_schedule_vm_route`).

    The pedal-GATHER runs F.arpeggio over the held companion. **T9 widens this to the BODY**:
    a spin span is claimed as `state_subject`, whole-span delegation (S5.6). The close
    (cadence) is the close engine's and still returns None.
    """
    if spec.figure_family == _VM_PEDAL_FAMILY:
        return (_PEDAL_RUNNER_FIGURE,) * spec.bars
    if spec.figure_family in _VM_SPUN_FAMILIES:
        return (STATE_SUBJECT,) * spec.bars
    return None


def phrase_indices(*, figurations: "tuple[FigurationSpec, ...] | list[FigurationSpec]") -> dict[int, int]:
    """start bar -> the span's PHRASE INDEX: its position among ALL the plan's figurations in bar order (the
    V001 span-stable axis), VM-eligible or not. One rule, read by `build_resolved_plan` and by the texture
    planner, whose `holder_by_bar` the render then checks against it (S1.0 C6)."""
    return {spec.start_bar: idx for idx, spec in enumerate(sorted(figurations, key=lambda f: f.start_bar))}


def span_locus(*, spec: FigurationSpec, phrase_index: int, base_subdivision: int) -> Locus:
    """The span's V001 Locus, the one the render draws at: segment 0 (a VM span is one segment) and the
    span's own start bar as the cross-span phase base. The SpanRecipe carried both as fields until S1.0 C6,
    always these two values; the planner's `holder_by_bar` and the render now read this one statement."""
    return Locus(phrase_index=phrase_index, segment=0, span_start_bar=spec.start_bar,
                 base_subdivision=base_subdivision, is_minor=spec.from_key.endswith("m"))


def build_resolved_plan(
    *, figurations: tuple[FigurationSpec, ...], recipes: dict[str, MinedFigureRecipe],
    base_subdivision: int,
) -> ResolvedPlan:
    """Build the ResolvedPlan: a SpanRecipe per VM-eligible span, keyed by its start_bar."""
    span_recipes: dict[int, SpanRecipe] = {}
    indices: dict[int, int] = phrase_indices(figurations=figurations)
    for spec in sorted(figurations, key=lambda f: f.start_bar):
        figure_bars = vm_figure_bars(spec=spec)
        if figure_bars is None:
            continue
        span_recipes[spec.start_bar] = SpanRecipe(
            start_bar=spec.start_bar, figure_bars=figure_bars, phrase_index=indices[spec.start_bar],
            base_subdivision=base_subdivision,
        )
    return ResolvedPlan(span_recipes=span_recipes, recipes=recipes)
