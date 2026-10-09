"""Tier C (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S9): REAL woven plans without composing, shared by the plan-time
fidelity tests. NOT collected (no `_test` suffix).

`woven_plan(genre, seed)` is the plan compose plays first on a woven piece: compose's prefix up to the plan
(`common.testing.spun_plans.drawn_prefix`), then its first subject the planner can plan (`driver_weave.first_plannable`,
the drawn subject being substitute 0, over compose's own `driver._planned`, a named private read), or None when the
piece is not woven (`composition_model.woven.is_woven`). Cached per (genre, seed): a plan costs 1-3 s. The genres are
the roster's imitative ones (`genres_on`), never named (M010).
"""
import dataclasses
import functools
from dataclasses import dataclass
from functools import cache

from common.domain import GeneratedSubjectPair
from common.testing.spun_plans import DrawnPrefix, SpunPlan, drawn_prefix, genres_on
from composition_model.woven import is_woven
from driver import _planned
from driver_pipeline import _draw_pair
from driver_route import shorter_route
from driver_weave import first_plannable, plannable
from driver_weave_attempt import Replan, _own_plan
from tracer import NULL_TRACER

IMITATIVE_GENRES: list[str] = genres_on("imitative")
TIER_C_SEEDS: tuple[int, ...] = (1, 2)
_SUBSTITUTE_REACH: int = 32     # draws past the first plannable subject a Tier C substitute is sought within


@dataclass(frozen=True)
class WovenPlan:
    spun: SpunPlan
    pair: GeneratedSubjectPair
    offset: int          # the draw offset of the subject the plan is built on (`first_plannable`)


def _replan(drawn: DrawnPrefix) -> Replan:
    return functools.partial(_planned, brief=drawn.brief, scoring=drawn.scoring, curve=drawn.curve, model=drawn.model,
                             tempo=drawn.brief.tempo_bpm)


@cache
def _drawn(genre: str, seed: int) -> DrawnPrefix:
    """The prefix compose PLAYS: the drawn one, or -- when no subject plans its drawn full route -- the one-shorter
    route's (`driver_route`, the route a condition of the development's draw)."""
    drawn: DrawnPrefix = drawn_prefix(genre=genre, seed=seed)
    if drawn.pair is None or not is_woven(brief=drawn.brief, pair=drawn.pair):
        return drawn
    if plannable(brief=drawn.brief, pair=drawn.pair, replan=_replan(drawn), model=drawn.model,
                 tracer=NULL_TRACER) is not None:
        return drawn
    shorter: dict | None = shorter_route(brief_dict={"genre": genre, "seed": seed}, brief=drawn.brief)
    return drawn if shorter is None else drawn_prefix(
        genre=genre, seed=seed, extra={"development_keys": shorter["development_keys"]})


@cache
def woven_plan(genre: str, seed: int) -> WovenPlan | None:
    """The plan of *genre* at *seed* compose plays first, and its pair; None when the piece is not woven."""
    drawn: DrawnPrefix = _drawn(genre, seed)
    if drawn.pair is None or not is_woven(brief=drawn.brief, pair=drawn.pair):
        return None
    pair, plan, offset = first_plannable(brief=drawn.brief, pair=drawn.pair, replan=_replan(drawn), model=drawn.model,
                                         tracer=NULL_TRACER)
    return WovenPlan(SpunPlan(brief=drawn.brief, scoring=drawn.scoring, plan=plan), pair, offset)


@cache
def substitute_pair(genre: str, seed: int, offset: int) -> GeneratedSubjectPair:
    """The pool pair *offset* draws past the first plannable one (`ResolvedBrief.draw_offset`, `driver_weave`)."""
    found: WovenPlan | None = woven_plan(genre, seed)
    assert found is not None, f"{genre} seed {seed} is not woven; it has no substitute"
    drawn: DrawnPrefix = _drawn(genre, seed)
    pair: GeneratedSubjectPair | None = _draw_pair(
        model=drawn.model, brief=dataclasses.replace(drawn.brief, draw_offset=found.offset + offset), tracer=NULL_TRACER)
    assert pair is not None
    return pair


@cache
def substitute(genre: str, seed: int) -> WovenPlan:
    """The next plannable substitute after the first plannable subject, with the plan the woven body plays for it (his
    R17: compose's own `driver._planned` on that pair)."""
    found: WovenPlan | None = woven_plan(genre, seed)
    assert found is not None, f"{genre} seed {seed} is not woven; it has no substitute"
    drawn: DrawnPrefix = _drawn(genre, seed)
    for step in range(1, _SUBSTITUTE_REACH):
        pair: GeneratedSubjectPair = substitute_pair(genre, seed, step)
        plan = _own_plan(replan=_replan(drawn), pair=pair, tracer=NULL_TRACER)
        if plan is not None:
            return WovenPlan(SpunPlan(brief=drawn.brief, scoring=drawn.scoring, plan=plan), pair, found.offset + step)
    assert False, f"{genre} seed {seed}: no plannable substitute within {_SUBSTITUTE_REACH} draws"


def all_woven(seeds: tuple[int, ...] = TIER_C_SEEDS) -> list[tuple[str, int, WovenPlan]]:
    """Every woven (genre, seed, plan) of the roster's imitative genres at *seeds*."""
    found = ((genre, seed, woven_plan(genre, seed)) for genre in IMITATIVE_GENRES for seed in seeds)
    return [(genre, seed, plan) for genre, seed, plan in found if plan is not None]
