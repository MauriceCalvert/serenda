"""Tier C (output/fortspinnung/plan_fidelity_spec.md S9): REAL woven plans without composing, shared by the plan-time
fidelity tests. NOT collected (no `_test` suffix).

`woven_plan(genre, seed)` is compose's plan prefix (`common.testing.spun_plans.plan_prefix`) plus the pair it planned
from, or None when the piece is not woven (`composition_model.woven.is_woven`). `SpunPlan` carries no pair (spec S9:
it should gain `pair`), so the pair is drawn again here by compose's own stage (`driver_pipeline._draw_pair`, a named
private read), deterministic for the brief. Cached per (genre, seed): a plan prefix costs 1-3 s. The genres are the
roster's imitative ones (`genres_on`), never named (M010).
"""
import dataclasses
from dataclasses import dataclass
from functools import cache

from common.domain import GeneratedSubjectPair
from common.testing.spun_plans import SpunPlan, genres_on, plan_prefix
from composition_model import get_model
from composition_model.woven import is_woven
from driver_pipeline import _draw_pair
from tracer import NULL_TRACER

IMITATIVE_GENRES: list[str] = genres_on("imitative")
TIER_C_SEEDS: tuple[int, ...] = (1, 2)


@dataclass(frozen=True)
class WovenPlan:
    spun: SpunPlan
    pair: GeneratedSubjectPair


@cache
def woven_plan(genre: str, seed: int) -> WovenPlan | None:
    """The real plan of *genre* at *seed* and its pair, or None when the piece is not woven."""
    spun: SpunPlan = plan_prefix(genre=genre, seed=seed)
    pair: GeneratedSubjectPair | None = _draw_pair(
        model=get_model(spun.brief.composition_model), brief=spun.brief, tracer=NULL_TRACER)
    return WovenPlan(spun, pair) if pair is not None and is_woven(brief=spun.brief, pair=pair) else None


@cache
def substitute_pair(genre: str, seed: int, offset: int) -> GeneratedSubjectPair:
    """The pool pair the weave would substitute at *offset* (`ResolvedBrief.draw_offset`, `driver_weave`)."""
    found: WovenPlan | None = woven_plan(genre, seed)
    assert found is not None, f"{genre} seed {seed} is not woven; it has no substitute"
    pair: GeneratedSubjectPair | None = _draw_pair(
        model=get_model(found.spun.brief.composition_model),
        brief=dataclasses.replace(found.spun.brief, draw_offset=offset), tracer=NULL_TRACER)
    assert pair is not None
    return pair


def all_woven(seeds: tuple[int, ...] = TIER_C_SEEDS) -> list[tuple[str, int, WovenPlan]]:
    """Every woven (genre, seed, plan) of the roster's imitative genres at *seeds*."""
    found = ((genre, seed, woven_plan(genre, seed)) for genre in IMITATIVE_GENRES for seed in seeds)
    return [(genre, seed, plan) for genre, seed, plan in found if plan is not None]
