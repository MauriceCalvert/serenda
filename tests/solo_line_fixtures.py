"""What the solo-line stage tests share: the slice, the two cases, the plan of a case, and the band a
realised share is held to (`docs/Tier3_Design/cello_prelude.md` S8.11-S8.13).

The slice is the corpus family whose model plans and grammar these tests exercise -- `data/models/<slice>/`
and `data/grammars/<slice>/`, promoted from `data/mined/cello_preludes/` -- read from the genre roster
(M010: a test never names a genre). A gate holds a share realised over many draws to Bach's own share for
that model, widened to two standard errors at his own count: a WILSON interval, so a share of 0 keeps a
band.

NOT collected (no `_test` suffix).
"""
from __future__ import annotations

import copy
import math

import random

from common.domain import HarmonicGrid, ModelPlan
from composition_model.solo_line_plan import model_files, model_labels, model_metre, model_plan, walk_grid
from composition_model.solo_line_quality import applied_dominants, load_applied
from composition_model.solo_line_walk import draw_walk
from composition_model.solo_line_walk_grammar import load_walk_grammar
from mix.consort_loader import load_consort_binding
from planner.key_journey_resolver import resolve_journey
from playability.playability_vertical_veto import voice_compasses
from tests.genre_fixture import form_field, plan_slice

_FORM = "solo_line"
MODELS = plan_slice(form=_FORM)
# The one voice a solo line is scored for, read from the roster's consort (M010).
COMPASS = voice_compasses(load_consort_binding(
    form_field(form=_FORM, field="consort"), voice_count=1).instruments)[0]
# Each major model in a key it is not written in: 1007 (G) in C, 1009 (C) in F.
CASES = (("1007", "C"), ("1009", "F"))
DRAWS = 200
# How many consecutive figure windows a piece holds its principal figure (#0513): the genre's own
# dial, read from the roster like the consort so a test never names a genre (M010).
HOLD_WINDOWS = int(form_field(form=_FORM, field="figure_hold_windows"))
_Z = 2.0


def drawn_grid(plan: ModelPlan, seed: int) -> tuple[HarmonicGrid, random.Random]:
    """The walk, its applied dominants and the grid of one draw, and the stream the layers after it read."""
    rng = random.Random(seed)
    walk = draw_walk(plan=plan, grammar=load_walk_grammar(slice_name=MODELS), rng=rng)
    secondaries = applied_dominants(plan=plan, walk=walk, shares=load_applied(slice_name=MODELS), rng=rng)
    _figurations, grid = walk_grid(plan=plan, walk=walk, secondaries=secondaries,
                                   key_journey=[(r.first_bar, r.key) for r in plan.regions], cadences=[])
    return grid, rng


def plan_of(bwv: str, home_key: str) -> ModelPlan:
    """The model BWV `bwv` put in `home_key`, on its own itinerary and metre."""
    model = copy.deepcopy(next(m for m in model_files(slice_name=MODELS) if m["identity"]["bwv"] == bwv))
    return model_plan(model=model, home_key=home_key, key_path=resolve_journey(home_key, model_labels(model=model)),
                      metre=model_metre(model=model))


def wilson(count: int, n: int) -> tuple[float, float]:
    """Bach's share `count / n` widened to two standard errors at his count `n`."""
    share = count / n
    centre = (share + _Z * _Z / (2 * n)) / (1 + _Z * _Z / n)
    half = _Z * math.sqrt(share * (1 - share) / n + _Z * _Z / (4 * n * n)) / (1 + _Z * _Z / n)
    return centre - half, centre + half
