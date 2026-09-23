"""Figure ISA -- a figure's realisation primitive binds to a figure family (S3).

The primitive -> family binding is code (the fixed engine); the figure -> primitive map is data
(base_recipes ``figures``). The note-making itself is the EXISTING figuration/cadence engine (A007):
a figure names a figure family, it does not introduce a new note maker. ``PRIMITIVES`` is the closed
set the recipe loader validates ``realize:`` against; ``bind_figure`` reports a figure's family (for
the plan tree and the "every figure binds" gate, S12).
"""
from __future__ import annotations

from common.constants import FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PEDAL
from device_schedule.device_schedule_recipe_types import FigureRecipe

# primitive (realize:) -> the figure family / cadence surface it realises (S3 table).
# suspend/oscillate realise as CADENCE TELLS at the close (not a figuration family); the trace
# reads the planned CadenceSpec's tells there, so their family is the descriptor "cadence".
_FAMILY_OF: dict[str, str] = {
    "state_subject": FIGURE_FAMILY_GESTURE,   # the drawn invariant cell, tiled/spun
    "broken_chord":  "arpeggio",       # chord-tone arpeggiation
    "scale":         "scalar",         # stepwise run
    "hold":          FIGURE_FAMILY_PEDAL,     # the held pedal-support voice
    "suspend":       "cadence",        # a prepared 4-3 suspension tell
    "oscillate":     "cadence",        # a cadential trill / neighbour tell
}

# The closed set of realisation primitives (the recipe loader rejects any other ``realize:``).
PRIMITIVES: frozenset[str] = frozenset(_FAMILY_OF)


def bind_figure(recipe: FigureRecipe) -> str:
    """The figure family *recipe* realises. Raises on an unbound primitive (a config error
    that slipped past the loader), naming the fix."""
    assert recipe.realize in _FAMILY_OF, (
        f"figure {recipe.name!r} realises {recipe.realize!r}, which has no figure-family "
        f"binding; known primitives: {sorted(_FAMILY_OF)}. Add a binding in figure_isa or fix "
        f"the recipe."
    )
    return _FAMILY_OF[recipe.realize]
