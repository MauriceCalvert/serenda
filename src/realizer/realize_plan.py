"""The carry-alongside resolved plan (recipe_driven_realizer.md S4.4).

`FigurationSpec` gains NO new field (rejects dual-source-of-truth, P4): the realizer join is by
`start_bar`. `build_resolved_plan` scans the frozen figuration spans and, for each span the
VM-eligibility policy marks, emits a `SpanRecipe` keyed by that span's `start_bar` (the exact
join `render_body` looks up). Phase 1 routes ONLY the pedal-GATHER span (`figure_family=="pedal"`)
whose upper voice runs `V.arpeggio` over the held pedal; body spins + the close stay legacy.

Implementation resolution (honest, vs S4.4's `blocks` signature): a device block expands into
one-OR-MANY FigurationSpecs (a trade/develop device splits), so a device-block-keyed SpanRecipe
would not match the sub-span `start_bar`s. We therefore build from the FIGURATIONS (whose
`start_bar`s ARE the join keys), not the device blocks -- correct where the design's blocks-join
is not. Multi-verb `expands` spread (S4.4) is a Phase-3 extension of `vm_verb_bars`.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import FigurationSpec
from realizer.realize_recipe import MinedVerbRecipe

_VM_PEDAL_FAMILY: str = "pedal"        # the gather span device_isa stamps (figure_family)
_PEDAL_RUNNER_VERB: str = "V.arpeggio"  # the pedal's single expands verb (base_recipes D.pedal)


@dataclass(frozen=True)
class SpanRecipe:
    start_bar: int                      # == FigurationSpec.start_bar (the join key)
    verb_bars: tuple[str, ...]          # one verb name per bar; len == spec.bars
    phrase_index: int                   # V001 span-stable position axis (cross-span variation)
    segment: int
    span_start_bar: int                 # the cross-span phase base (determinism)
    base_subdivision: int               # the genre grain (condition_currency, S6.4)


@dataclass(frozen=True)
class ResolvedPlan:
    span_recipes: dict[int, SpanRecipe]     # start_bar -> SpanRecipe (VM-eligible spans only)
    recipes: dict[str, MinedVerbRecipe]     # verb name -> mined recipe


def vm_verb_bars(*, spec: FigurationSpec) -> "tuple[str, ...] | None":
    """The per-bar verb assignment for a VM-eligible span, or None when the span stays legacy.
    Phase 1: only the pedal-GATHER (its upper voice runs V.arpeggio/broken_chord over the held
    pedal). Body spins (spun_dialogue) and the close (cadence) return None."""
    if spec.figure_family == _VM_PEDAL_FAMILY:
        return (_PEDAL_RUNNER_VERB,) * spec.bars
    return None


def build_resolved_plan(
    *, figurations: tuple[FigurationSpec, ...], recipes: dict[str, MinedVerbRecipe],
    base_subdivision: int,
) -> ResolvedPlan:
    """Build the ResolvedPlan: a SpanRecipe per VM-eligible span, keyed by its start_bar."""
    span_recipes: dict[int, SpanRecipe] = {}
    for idx, spec in enumerate(sorted(figurations, key=lambda f: f.start_bar)):
        verb_bars = vm_verb_bars(spec=spec)
        if verb_bars is None:
            continue
        span_recipes[spec.start_bar] = SpanRecipe(
            start_bar=spec.start_bar, verb_bars=verb_bars, phrase_index=idx, segment=0,
            span_start_bar=spec.start_bar, base_subdivision=base_subdivision,
        )
    return ResolvedPlan(span_recipes=span_recipes, recipes=recipes)
