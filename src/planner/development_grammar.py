"""Which promoted device grammar an imitative development walks, and how long each device runs.

One engine (A002): the imitative development reuses the device-schedule grammar LOADER and the
shared device RECIPES as pure pieces rather than re-deriving either. Both come from
`device_schedule/`, the lower layer, never from `composition_model` -- the models import the
planner, so that dependency runs one way only and a `planner` module reaching back would be the
cycle it looks like. What this family adds is in its siblings: the walk (`development_walk`), the
conditioned draw and its five conditions (`development_draw`), the panel spans
(`development_panels`), the spread over the key areas (`development_spread`), the layout and its
fit (`development_tiler`), the ground's realisation (`development_ground`), the trade links
(`development_links`), the cells and the pile (`development_cells`), the equal-gap ruler
(`development_ruler`) and the causes (`development_placer`).
"""
from __future__ import annotations

from typing import Callable

from common.domain import ResolvedBrief
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from device_schedule.device_schedule_grammars import grammar_for
from device_schedule.device_schedule_grammar_recipes import load_recipes
from device_schedule.device_schedule_recipe_types import Recipes

# The exposition has just stated the subject alone, voice by voice; opening the development on
# another solo says the same thing twice. A design bound on the OPENER only -- `D.solo` still
# appears mid-walk, where it is the relief between trades that the compound carrier wants.
IMITATIVE_FORBIDDEN_OPENERS: frozenset[str] = frozenset({"D.solo"})

# The shared authored device recipes, loaded once per process (the file is read a single time).
_RECIPES_CACHE: "Recipes | None" = None


def _recipes() -> Recipes:
    global _RECIPES_CACHE
    if _RECIPES_CACHE is None:
        _RECIPES_CACHE = load_recipes()
    return _RECIPES_CACHE


def development_grammar(*, brief: ResolvedBrief) -> ScheduleGrammar:
    """The promoted grammar this genre's development walks, refused when the genre names none."""
    assert brief.device_grammar, (
        f"genre {brief.genre!r} declares no `device_grammar:`; an imitative development walks a "
        f"promoted grammar under data/grammars/device_schedule/<slice>.yaml -- name the slice in "
        f"the genre file (the invention names `inventions`; a genre without its own mine names "
        f"`inventions` as an explicit proxy, ruling 2026-09-18)")
    return grammar_for(schedule_type=brief.device_grammar)


def bars_of_grammar(*, grammar: ScheduleGrammar) -> Callable[[str], int]:
    """The device -> bars reader for a grammar: its own MINED span where it has one, else the
    shared authored base recipe.

    The same expression `device_schedule_geometry.span_bars_of` builds from a brief, keyed on the
    grammar instead of on `schedule_type` -- the imitative development walks its OWN slice, not the
    device-schedule Form's. That module is at 79/80 statements, so the brief-keyed wrapper
    delegates to this one when it is next touched, not now."""
    return lambda dev: grammar.bars_of(dev, base=_recipes().span_bars(dev))


def forbidden_openers(*, grammar: ScheduleGrammar) -> frozenset[str]:
    """The devices the development's walk may not OPEN on: the recipes' own non-tonic pedal
    openers (a pedal opener plants an inverted arrival, #0320) union the imitative one."""
    return IMITATIVE_FORBIDDEN_OPENERS | _recipes().non_tonic_pedal_openers(among=grammar.start)
