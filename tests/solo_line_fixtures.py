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

from common.domain import ModelPlan
from composition_model.solo_line_plan import model_files, model_labels, model_metre, model_plan
from planner.key_journey_resolver import resolve_journey
from tests.genre_fixture import plan_slice

MODELS = plan_slice(form="solo_line")
# Each major model in a key it is not written in: 1007 (G) in C, 1009 (C) in F.
CASES = (("1007", "C"), ("1009", "F"))
DRAWS = 200
_Z = 2.0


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
