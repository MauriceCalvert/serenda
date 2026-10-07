"""The woven body's substitute-on-refuse loop, split out of ``driver`` (M008).

The woven 3-voice sinfonia (``weave.weave_realise``) honestly refuses a subject whose complex does not
admit the seed's itinerary; the loop then substitutes the next pool subject (operator ruling 2026-08-31)
and RE-PLANS for it (his R17, 2026-10-05: a substitute's pair-derived plan facts are recomputed for it),
so every subject is woven against its own plan.

The weave also returns the strettos its search DEPLOYED (``weave.weave_deployed``, nvoice_parts.md S10.6
item 150): only the search knows which parts a planned stretto sounded on, so the
loop traces them and ``sounded_strettos`` writes their parts onto the plan's entries for the mix.
"""
import dataclasses
import logging
import typing

from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_part_homes import PartHomes
from common.domain_plan import GRAIL_DEVICE_TREATMENTS
from common.domain_realisation_entry import WovenRecord
from composition_model.base import CompositionModel
from driver_pipeline import _draw_pair, cadence_notes
from tracer import Tracer
from tracer_recording import RecordingTracer
from weave import weave_realise
from weave.weave_complex import pair_material
from weave.weave_deployed import DeployedStretto
from weave.weave_stamp import WovenStamp, woven_stamp

_logger: logging.Logger = logging.getLogger(__name__)

# The honest-refuse backstop for the woven substitution loop: at most this many pool subjects are
# tried before the compose refuses (operator ruling 2026-08-31). It is set ABOVE any current frame's
# consort+arch pool, so the loop -- which breaks at the FIRST assembling subject -- reaches this cap
# only when the WHOLE pool refuses the seed's journey (a genuine refuse, "choose another seed"), never
# because the cap is too low. The draw offset wraps mod the pool, so exhaustion is real, not an index.
_WEAVE_SUBSTITUTION_CAP: int = 256
# How many subjects `first_plannable` asks the planner for before it refuses the SEED. Measured 2026-10-06 (fugue4 and
# organ_trio, seeds 1-24, plan_fidelity_spec.md S21): a seed the planner can plan finds its first plannable subject at
# draw offset 0 or 1 (39 of 39); a seed it cannot (9) plans no subject within 40 -- its key journey holds no
# development, whatever the subject. Eight times the measured reach refuses such a seed in seconds, not minutes.
_PLAN_WALK_CAP: int = 8


class Replan(typing.Protocol):
    """compose's plan for a pair (``driver._planned`` with the piece's brief, scoring, curve, model and tempo bound),
    everything it states traced into *tracer*."""

    def __call__(self, *, pair: GeneratedSubjectPair | None, tracer: Tracer) -> FormalPlan: ...


def _weave_body_substituting(
    *, brief: ResolvedBrief, plan: FormalPlan, first: int, replan: Replan, pair: GeneratedSubjectPair,
    scoring: Scoring, model: CompositionModel, all_notes: list[Note], tracer: Tracer,
) -> tuple[GeneratedSubjectPair, FormalPlan, tuple[DeployedStretto, ...], WovenRecord]:
    """Weave the body, SUBSTITUTING the next pool subject when the weaver honestly refuses the current
    one (operator ruling 2026-08-31: ~40% of the certified triples do not admit a given seed's weave
    itinerary), and RE-PLANNING for each substitute (his R17, 2026-10-05). *pair* and *plan* are the first
    plannable subject's, at draw offset *first* (``first_plannable``), its plan built and traced by compose; a
    substitute at draw offset k (``pool[start+k]``, via the brief's ``draw_offset``) gets ``replan``'s plan for it,
    its interior cadences stamped from that plan, until one assembles or the pool is exhausted (the honest refuse).
    A substitute the PLANNER refuses (``_own_plan``: it raises, as the engine refuses everything) is refused like one
    the weave refuses -- measured on the first R17 screen (2026-10-06), where organ_trio C 2 and C 5 died at an
    entry-seat refusal and fugue4 C 1 at the development draw, on substitutes the old loop never planned.

    WHY RE-PLAN (measured 2026-09-22 and 2026-10-06). The frame fixes the entry schedule (subject span and
    ``invertible_at`` are pool-invariant), but not the plan facts the planner derives from the pair: the
    ``treatment`` of a device entry (from the pair's certified stretto offsets, 66 of 391), the exposition
    answer's ``local_key`` and ``key_windows`` (from ``answer_type``, 203 real / 188 tonal, which feed the
    harmonic grid), the device delays, and the entry slots' best-fit roots. Weaving a substitute against the
    drawn pair's plan played facts it does not have (E12 PLAN_PAIR_RESIDUE: 4 of the 7 screen pieces) and
    let the walk choose whichever subject happened to fit ANOTHER subject's plan (organ_trio C 2 walked 82).
    Re-planned, every subject is judged against its own plan, and the plan that comes back is the one that
    played -- its spans, cadences and attestation read it.

    The trace states the drawn pair's plan as compose built it; each substitute's plan is recorded
    (``tracer_recording.RecordingTracer``) and replayed, after an ``L2w Re-plan`` line, only for the
    subject that plays, so a refused subject's plan leaves no line.

    A draw whose weave MATERIAL (``weave_complex.pair_material``) already refused is neither planned nor
    woven again: the pool's answer-clean walk (``subject_source_dcp_select._select_row``) lands several draw
    offsets on one row (finding #0376), and one row is one pair, so one plan and one deterministic refusal (A005).

    Returns the pair that PLAYED, which the ``L1 Subject`` line and the .brief's ``drawn_subject`` name; the
    plan it played; the strettos the weave DEPLOYED, in bar order (``weave.weave_deployed``, design item 150),
    each traced as one ``L2w Stretto`` line (the mix reads them through ``sounded_strettos``); and the woven
    body's REALISATION RECORD (plan_fidelity_spec.md S4) for the fidelity attestation (``driver_woven_attest``)."""
    # The parts' DRAWN homes, the PLAN's (his R16: drawn once on the seed where the plan is finalised; T1d.1,
    # nvoice_parts.md S3.1/S3.4): a substitute below re-draws the material (`draw_offset`), never the homes. Empty --
    # and untraced -- on every formation that draws none.
    homes: PartHomes = plan.part_homes
    for home in homes.homes:
        tracer.trace_decision(f"L2w Home part {home.part}: centre {home.centre}, window {home.window} (drawn)")
    refused: set[tuple] = set()
    for attempt in range(first, _WEAVE_SUBSTITUTION_CAP):
        if attempt > first:
            pair = _redraw(brief=brief, model=model, offset=attempt, tracer=tracer)
        material: tuple = pair_material(pair)
        if material in refused:
            _logger.info("weave: the subject at draw_offset %d repeats one that already refused; not planned or "
                         "woven again (the weave is deterministic)", attempt)
            continue
        recorded: RecordingTracer = RecordingTracer()
        own: FormalPlan | None = _own_plan(replan=replan, pair=pair, tracer=recorded) if attempt > first else plan
        planned: bool = own is not None or attempt == first
        woven = weave_realise.realise_notes(
            pair=pair, scoring=scoring, plan=own, homes=homes,
            stamps=interior_stamps(plan=own, brief=brief, scoring=scoring),
            close=final_close(plan=own, brief=brief, scoring=scoring)) if planned else None
        if woven is None:
            _logger.info("weave: draw_offset %d (subject %s) refused", attempt, pair.source_stem)
            refused.add(material)
            continue
        if attempt > first:
            tracer.trace_decision(f"L2w Re-plan: the subject at draw_offset {attempt} plays its own plan (R17), "
                                  f"stated below; the plan above was the subject's at draw_offset {first}")
            recorded.replay(tracer)
        return pair, own, *_traced(woven, all_notes, tracer)
    assert False, (
        f"weave: no subject in the frame's pool admits its own plan for seed {brief.seed} within "
        f"{_WEAVE_SUBSTITUTION_CAP} substitutions -- the frame needs weave-admissible subjects, or "
        f"choose another seed")


def first_plannable(*, brief: ResolvedBrief, pair: GeneratedSubjectPair, replan: Replan, model: CompositionModel,
                    tracer: Tracer) -> tuple[GeneratedSubjectPair, FormalPlan, int]:
    """A woven piece's first subject the PLANNER can plan, its plan and its draw offset, from the drawn *pair* on:
    the drawn subject is substitute 0, and a subject the planner refuses is refused whichever draw it is (measured
    2026-10-06: the spread seed start gave fugue4 C 1 a first subject its development draw cannot place). The plan
    that plans is traced as compose always traced it -- recorded, then replayed in order -- and a refused one
    states nothing. Refused when no subject in the pool plans."""
    for offset in range(_PLAN_WALK_CAP):
        if offset:
            pair = _redraw(brief=brief, model=model, offset=offset, tracer=tracer)
        recorded: RecordingTracer = RecordingTracer()
        plan: FormalPlan | None = _own_plan(replan=replan, pair=pair, tracer=recorded)
        if plan is not None:
            recorded.replay(tracer)
            return pair, plan, offset
    assert False, (
        f"weave: the planner refuses the first {_PLAN_WALK_CAP} subjects for seed {brief.seed} -- a seed whose FORM "
        f"cannot be planned (its key areas hold no development), whatever the subject: choose another seed")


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


def _traced(woven: tuple[list[Note], tuple[DeployedStretto, ...], WovenRecord], all_notes: list[Note],
            tracer: Tracer,
            ) -> tuple[tuple[DeployedStretto, ...], WovenRecord]:
    """*woven*'s notes added to *all_notes*, its strettos and record returned -- each deployed stretto traced
    as one ``L2w Stretto`` line."""
    notes, strettos, record = woven
    all_notes.extend(notes)
    for s in strettos:
        tracer.trace_decision(
            f"L2w Stretto bar {s.bar}: the subject sounded in v{s.lead} and, {s.delay} later, in "
            f"v{s.follower}")
    return strettos, record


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


def sounded_strettos(plan: FormalPlan, strettos: tuple[DeployedStretto, ...]) -> FormalPlan:
    """The plan with each DEPLOYED woven stretto's parts written onto its planned entry (design item 150):
    that entry's ``sounding_parts`` becomes ``(lead, follower)``, the parts that actually sounded the subject,
    which the mix's lead timeline and subject-statement exemption read in place of the PLANNED
    ``lead_voice``. Every other entry is unchanged, and no stretto returns ``plan`` itself.

    A recorded stretto must land on exactly one entry the plan scheduled as a stretto at its bar: the weave
    refuses a subject whose planned device it cannot deploy (his R1), and it never deploys one the plan did not
    schedule, so a
    record without its entry is a defect of the search's record, not a plan to amend."""
    if not strettos:
        return plan
    entries: list[EntrySpec] = list(plan.entries)
    for s in strettos:
        at: list[int] = [i for i, e in enumerate(entries) if e.bar == s.bar and e.treatment in GRAIL_DEVICE_TREATMENTS]
        assert len(at) == 1, (
            f"weave: the search recorded a stretto at bar {s.bar}, but the plan schedules {len(at)} stretto "
            f"entries there (treatments at bar {s.bar}: {[e.treatment for e in entries if e.bar == s.bar]}); "
            f"a recorded stretto the plan did not schedule is a defect of the weaver's record "
            f"(weaver_search_steps.recorded)")
        assert entries[at[0]].sounding_parts is None, (
            f"weave: the stretto entry at bar {s.bar} already carries sounding parts "
            f"{entries[at[0]].sounding_parts}; each planned stretto deploys at most once, so a second record "
            f"for it is a defect of the weaver's record")
        entries[at[0]] = dataclasses.replace(entries[at[0]], sounding_parts=(s.lead, s.follower))
    return dataclasses.replace(plan, entries=entries)
