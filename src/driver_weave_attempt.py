"""A woven subject's attempt, split out of ``driver_weave`` (M008): the subject at a draw offset drawn (``_redraw``),
planned on its own (his R17, 2026-10-05; ``_own_plan``), CERTIFIED against that plan before it is taken (``certify``,
plan_execute.md S4.2) and then woven (``weave_against``). The weave's fixed blocks (``interior_stamps``) and the
walking plan's aim (``final_close``) are read here, where the weave is. (The substitute that was woven here when the
weave refused a subject went with the search, plan_execute.md S7.3: the executor never refuses a certified subject.)
"""
import dataclasses
import logging
import typing

from common.domain import FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_part_homes import PartHomes
from common.domain_realisation_entry import WovenRecord
from composition_model.base import CompositionModel
from driver_pipeline import _draw_pair, cadence_notes
from tracer import Tracer
from weave import weave_realise
from weave.weave_certificate import uncovered
from weave.weave_stretto_certificate import certify_strettos
from weave.weave_register import complex_from_scoring
from weave.weave_deployed import DeployedStretto
from weave.weave_stamp import WovenStamp, woven_stamp

_logger: logging.Logger = logging.getLogger(__name__)

class Replan(typing.Protocol):
    """compose's plan for a pair (``driver._planned`` with the piece's brief, scoring, curve, model and tempo bound),
    everything it states traced into *tracer*."""

    def __call__(self, *, pair: GeneratedSubjectPair | None, tracer: Tracer) -> FormalPlan: ...


Woven = tuple[list[Note], tuple[DeployedStretto, ...], WovenRecord]


def weave_against(*, pair: GeneratedSubjectPair, plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring,
           homes: PartHomes) -> Woven:
    """*pair* woven against *plan* (``weave_realise.realise_notes``), its interior cadences and final close placed."""
    return weave_realise.realise_notes(
        pair=pair, scoring=scoring, plan=plan, homes=homes,
        stamps=interior_stamps(plan=plan, brief=brief, scoring=scoring),
        close=final_close(plan=plan, brief=brief, scoring=scoring))


def _redraw(*, brief: ResolvedBrief, model: CompositionModel, offset: int, tracer: Tracer) -> GeneratedSubjectPair:
    """The pool subject at draw offset *offset* (``ResolvedBrief.draw_offset``), named in the trace by ``_draw_pair``."""
    pair: GeneratedSubjectPair | None = _draw_pair(
        model=model, brief=dataclasses.replace(brief, draw_offset=offset), tracer=tracer)
    assert pair is not None, "the imitative model always draws a pair on the woven path"
    return pair


def _own_plan(*, replan: Replan, pair: GeneratedSubjectPair, tracer: Tracer) -> FormalPlan | None:
    """*pair*'s own plan, or None where the planner REFUSES it. The planner refuses a pair by raising, as the whole
    engine does (L021, L030, ``driver_refusal``): on a woven piece that refuses that subject, exactly as a weave
    refusal does, and the next one is drawn -- the drawn subject included (``first_plannable``)."""
    try:  # lawcheck: L001 a planner refusal signals only by raising (driver_refusal); on a woven piece it refuses that subject, never the piece -- nothing is planned around or degraded, the next subject is drawn
        return replan(pair=pair, tracer=tracer)
    except AssertionError as refusal:
        _logger.info("weave: the planner refused the subject %s: %s", pair.source_stem,
                     str(refusal).splitlines()[0] if str(refusal) else "(no message)")
        return None


def interior_stamps(*, plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring) -> tuple[WovenStamp, ...]:
    """The plan's INTERIOR cadences -- every planned cadence inside the body, the final lying past it -- each rendered
    once by the cadence stage's own sound (``cadence_notes``) as the weave's fixed block (``weave.weave_stamp``): the
    search marches into it and supports the parts it leaves free; the cadence stage then stamps the same notes. Empty
    on a continuous genre, which plans none."""
    interior = [c for c in plan.cadences if c.bar <= plan.body_bars]
    exposition_end: int = plan.entries[brief.thematic_voices - 1].bar
    assert all(c.bar - c.bars >= exposition_end for c in interior), (
        f"an interior cadence (bars {[c.bar for c in interior]}) falls inside the exposition (to bar {exposition_end}): the "
        f"key journey keeps arrivals out of it (journey_bounds), so the plan and the weave disagree")
    return tuple(woven_stamp(bar=c.bar, bars=c.bars, notes=cadence_notes(spec=c, plan=plan, brief=brief, scoring=scoring),
                             metre=brief.metre, key=c.local_key) for c in interior)


def final_close(*, plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring) -> tuple[Note, ...]:
    """The plan's FINAL cadence as the cadence stage will stamp it (``cadence_notes``: plan-time facts only), handed to
    a plan whose episodes WALK (``FormalPlan.episode_idiom``, ``weave.weave_walk_fill``) as its last episode's aim and
    context (design_fortspinnung.md S8.13.15). Empty for every other plan, whose weave never reads past the body."""
    if not plan.episode_idiom:
        return ()
    return tuple(n for c in plan.cadences if c.bar > plan.body_bars
                 for n in cadence_notes(spec=c, plan=plan, brief=brief, scoring=scoring))


Certify = typing.Callable[..., tuple[FormalPlan, str | None]]


def certify(*, pair: GeneratedSubjectPair, plan: FormalPlan, brief: ResolvedBrief,
            scoring: Scoring) -> tuple[FormalPlan, str | None]:
    """Certify the registered device blocks and the other fixed stations before weaving."""
    cx = complex_from_scoring(pair=pair, scoring=scoring, homes=plan.part_homes)
    stamps = interior_stamps(plan=plan, brief=brief, scoring=scoring)
    certified, why = certify_strettos(cx=cx, plan=plan, stamps=stamps)
    if why is not None:
        return certified, why
    return certified, uncovered(cx=cx, plan=certified, stamps=stamps)
