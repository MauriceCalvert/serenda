"""DRAW the FORM a piece takes, once, from the slice and the seed (R10 S9/S10 wiring).

    drawn_form(slice_name=..., seed=...) -> (Archetype, ArchetypeLayout)
    composed_plan(slice_name=..., seed=..., mode=..., home_key=...) -> ModelPlan

The other half of `solo_line_synth`'s purity contract, and it exists for the same reason. A solo
line's architecture is derived FIVE separate times -- `pinned_metre` and `journey_labels` above the
Form, `body_bars`, `plan_spine` and `build_spans` inside it -- and the five agree only because every
draw behind them is a pure, memoized function of what the resolve-time hooks can see.
`synthesized_plan` holds the metre and the key itinerary; the archetype and its realised phase
tiling are here.

THE LENGTH IS NOT A FIELD, it is `layout.bars` -- the sum of the phases drawn. S9.3: an archetype
scales by ADDING phases at its own phase length, never by stretching them, so the length is a
consequence of the tiling and there is nothing to reconcile it against. That is what retired S2's
`admissible_lengths` / `draw_bars` feasibility apparatus.

KEYED ON `(slice, seed)` AND NOT THE TRIPLE. The archetype vocabulary is mode-free -- a shape is a
phase tiling and a device count, and `archetypes.yaml` names no key -- so the mode never reaches
this draw, and a contract of two is stronger than one of three. The mode still governs the
ITINERARY, which is `synthesized_plan`'s half.

ONE STREAM, CONSUMED IN A FIXED ORDER, exactly as `solo_line_synth` states for its own: a draw
inserted in the middle of it changes every piece after that point, so append and never insert.

`composed_plan` is the ONE construction of the whole plan from those draws, shared by the Form and
its tests: a test that assembled its own plan could pair a metre, an itinerary and a form the
compose path never draws together, and measure a piece nobody composes.
"""
from __future__ import annotations

import random
from functools import lru_cache

from common.domain import ModelPlan
from common.domain_archetype import Archetype, ArchetypeLayout
from composition_model.solo_line_archetype import realise
from composition_model.solo_line_archetype_grammar import load_archetypes
from composition_model.solo_line_form_rules import load_form_rules
from composition_model.solo_line_plan import model_files, model_metre
from composition_model.solo_line_rules_plan import rules_plan
from composition_model.solo_line_synth import synthesized_plan
from planner.key_journey_resolver import resolve_journey

# This draw's own stream, kept apart from the synthesis's and from the plan's.
_FORM_RNG_SALT = 4703


@lru_cache(maxsize=None)
def drawn_form(*, slice_name: str, seed: int) -> tuple[Archetype, ArchetypeLayout]:
    """The shape this piece is, and that shape realised into phases with their bars.

    The two come out of ONE call on one stream because they are one decision -- which form, then
    that form's own phases -- and splitting them across two memoized entries would either draw the
    stream twice or make the second silently depend on the first having been asked for.

    The shape is drawn UNIFORMLY over the slice's forms rather than weighted by `attested_by`: each
    is attested twice, so the two readings agree anyway, and weighting a two-member enumeration by
    its counts is fitting a distribution to four preludes -- the move S9 exists to refuse."""
    shapes = load_archetypes(slice_name=slice_name)
    rng = random.Random(seed + _FORM_RNG_SALT)
    archetype = shapes[rng.randrange(len(shapes))]
    return archetype, realise(rng=rng, archetype=archetype)


def composed_plan(*, slice_name: str, seed: int, mode: str, home_key: str) -> ModelPlan:
    """The plan a compose builds for this triple in `home_key`: the synthesis's metre and key
    itinerary, this seed's drawn form, and the surface still read from the model file in the
    piece's own metre (S6.4)."""
    synth = synthesized_plan(slice_name=slice_name, seed=seed, mode=mode)
    archetype, layout = drawn_form(slice_name=slice_name, seed=seed)
    return rules_plan(slice_name=slice_name, seed=seed, mode=mode, home_key=home_key,
                      key_path=resolve_journey(home_key=home_key, journey=list(synth.itinerary)),
                      metre=synth.metre, itinerary=synth.itinerary, layout=layout,
                      archetype=archetype, rules=load_form_rules(slice_name=slice_name),
                      model=_surface(slice_name=slice_name, metre=synth.metre))


def _surface(*, slice_name: str, metre: tuple[int, int]) -> dict:
    """The model file the five SURFACE tables are still read from (S6.4), picked by the METRE.

    Nothing of the architecture comes from here any more. What does -- `bass`, `top`, `clock`,
    `figure`, `weave` -- is measured per BAR or per BEAT, so the metre is not a preference: a
    half-bar figure window does not divide a 3/4 bar at all, and a strike histogram counted in 4/4
    describes no 3/4 piece. S4's engine swap and S5 are what remove this last read."""
    found = [m for m in model_files(slice_name=slice_name) if model_metre(model=m) == tuple(metre)]
    assert len(found) == 1, (
        f"data/models/{slice_name} holds {len(found)} models in {metre[0]}/{metre[1]}, and the "
        f"surface tables are read per metre (S6.4): the slice needs exactly one model for each "
        f"metre its form rules attest")
    return found[0]
