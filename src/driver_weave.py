"""The woven body's substitute-on-refuse loop, split out of ``driver`` (M008).

The woven 3-voice sinfonia (``weave.weave_realise``) honestly refuses a subject whose complex does not
admit the seed's itinerary; the loop then substitutes the next pool subject (operator ruling 2026-08-31)
and RE-PLANS for it (his R17, 2026-10-05: a substitute's pair-derived plan facts are recomputed for it),
so every subject is woven against its own plan.

The weave also returns the strettos its search DEPLOYED (``weave.weave_deployed``, nvoice_parts.md S10.6
item 150): only the search knows which parts a planned stretto sounded on, so the
loop traces them and ``sounded_strettos`` writes their parts onto the plan's entries for the mix.

The substitutes run on the machine's workers (``driver_weave_walk``, plan_fidelity_spec.md S33): each is one
``attempt`` (drawn, planned and woven into its own recordings), and the walk resolves them in draw order, so the piece
and its trace are the serial walk's whatever the worker count.
"""
import dataclasses
import functools
import logging

from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_part_homes import PartHomes
from common.domain_plan import GRAIL_DEVICE_TREATMENTS
from common.domain_realisation_entry import WovenRecord
from composition_model.base import CompositionModel
from driver_weave_attempt import Certify, Replan, Woven, _own_plan, _redraw, attempt, weave_against
from driver_weave_walk import first_woven
from tracer import Tracer
from tracer_recording import RecordingTracer
from weave.weave_complex import pair_material
from weave.weave_deployed import DeployedStretto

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


def _weave_body_substituting(
    *, brief: ResolvedBrief, plan: FormalPlan, first: int, replan: Replan, pair: GeneratedSubjectPair,
    scoring: Scoring, model: CompositionModel, all_notes: list[Note], tracer: Tracer, walk_workers: int = 1,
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
    body's REALISATION RECORD (plan_fidelity_spec.md S4) for the fidelity attestation (``driver_woven_attest``).

    The drawn subject is woven here, in process; the substitutes after it are tried *walk_workers* at a time
    (``driver_weave_walk.first_woven``; 1 = one after another, in process), with the serial walk's answer."""
    # The parts' DRAWN homes, the PLAN's (his R16: drawn once on the seed where the plan is finalised; T1d.1,
    # nvoice_parts.md S3.1/S3.4): a substitute below re-draws the material (`draw_offset`), never the homes. Empty --
    # and untraced -- on every formation that draws none.
    homes: PartHomes = plan.part_homes
    for home in homes.homes:
        tracer.trace_decision(f"L2w Home part {home.part}: centre {home.centre}, window {home.window} (drawn)")
    drawn: Woven | None = weave_against(pair=pair, plan=plan, brief=brief, scoring=scoring, homes=homes)
    if drawn is not None:
        return pair, plan, *_traced(drawn, all_notes, tracer)
    _logger.info("weave: draw_offset %d (subject %s) refused", first, pair.source_stem)
    tried, winner = first_woven(
        attempt=functools.partial(attempt, brief=brief, model=model, replan=replan, scoring=scoring, homes=homes),
        offsets=range(first + 1, _WEAVE_SUBSTITUTION_CAP), refused=frozenset({pair_material(pair)}),
        workers=walk_workers)
    for substitute in tried:
        substitute.drawn.replay(tracer)
    assert winner is not None and winner.plan is not None and winner.woven is not None, (
        f"weave: no subject in the frame's pool admits its own plan for seed {brief.seed} within "
        f"{_WEAVE_SUBSTITUTION_CAP} substitutions -- the frame needs weave-admissible subjects, or "
        f"choose another seed")
    tracer.trace_decision(f"L2w Re-plan: the subject at draw_offset {winner.offset} plays its own plan (R17), "
                          f"stated below; the plan above was the subject's at draw_offset {first}")
    winner.planned.replay(tracer)
    return winner.pair, winner.plan, *_traced(winner.woven, all_notes, tracer)


def plannable(*, brief: ResolvedBrief, pair: GeneratedSubjectPair, replan: Replan, model: CompositionModel,
              tracer: Tracer, certify: Certify | None = None) -> tuple[GeneratedSubjectPair, FormalPlan, int] | None:
    """A woven piece's first subject the PLANNER can plan, its plan and its draw offset, from the drawn *pair* on:
    the drawn subject is substitute 0, and a subject the planner refuses is refused whichever draw it is (measured
    2026-10-06: the spread seed start gave fugue4 C 1 a first subject its development draw cannot place). The plan
    that plans is traced as compose always traced it -- recorded, then replayed in order -- and a refused one
    states nothing. With *certify* (`driver_weave_attempt.certify`) a subject is taken only where its plan's
    certificate covers every fixed station (plan_execute.md S4.2): one that does not is refused as a planner refusal
    is, its reason logged, and the walk ranks on through the pool (`_WEAVE_SUBSTITUTION_CAP`): certification is the
    subject's, never the form's. None when no subject in the measured reach plans (`_PLAN_WALK_CAP`): the FORM cannot
    be planned (`driver_route`)."""
    planned: bool = False
    for offset in range(_WEAVE_SUBSTITUTION_CAP if certify is not None else _PLAN_WALK_CAP):
        if offset == _PLAN_WALK_CAP and not planned:
            return None                         # the FORM: no subject in the measured reach plans (`_PLAN_WALK_CAP`)
        if offset:
            pair = _redraw(brief=brief, model=model, offset=offset, tracer=tracer)
        recorded: RecordingTracer = RecordingTracer()
        plan: FormalPlan | None = _own_plan(replan=replan, pair=pair, tracer=recorded)
        planned = planned or plan is not None
        why: str | None = None if plan is None or certify is None else certify(pair=pair, plan=plan)
        if why is not None:
            _logger.warning("weave: draw_offset %d (subject %s) is not certified: %s", offset, pair.source_stem, why)
        if plan is not None and why is None:
            recorded.replay(tracer)
            return pair, plan, offset
    assert not planned, (
        f"weave: no subject within {_WEAVE_SUBSTITUTION_CAP} draws is certified for its own plan for seed {brief.seed} "
        f"(plan_execute.md S4.2): every plannable subject leaves a station with no candidate -- choose another seed")
    return None


def form_refusal(brief: ResolvedBrief) -> str:
    """The refusal of a seed whose FORM no subject can plan, on whatever route it walks."""
    return (
        f"weave: the planner refuses the first {_PLAN_WALK_CAP} subjects for seed {brief.seed} on the route "
        f"{'-'.join(brief.subject_key_path)} -- a seed whose FORM cannot be planned whatever the subject: its key areas "
        f"seat no development walk the grammar draws. The planner's own reasons (each subject's development draw "
        f"refusal: the areas and the rejected conditions) are logged above by driver_weave_attempt; choose another seed")


def first_plannable(*, brief: ResolvedBrief, pair: GeneratedSubjectPair, replan: Replan, model: CompositionModel,
                    tracer: Tracer) -> tuple[GeneratedSubjectPair, FormalPlan, int]:
    """`plannable`, refused when the form cannot be planned on the brief's own route (the census tools ask that)."""
    found = plannable(brief=brief, pair=pair, replan=replan, model=model, tracer=tracer)
    assert found is not None, form_refusal(brief)
    return found


def _traced(woven: tuple[list[Note], tuple[DeployedStretto, ...], WovenRecord], all_notes: list[Note],
            tracer: Tracer,
            ) -> tuple[tuple[DeployedStretto, ...], WovenRecord]:
    """*woven*'s notes added to *all_notes*, its strettos and record returned -- each deployed stretto traced
    as one ``L2w Stretto`` line, each varied entry as its ``L2w Variation`` line (``WovenRecord.variations``)."""
    notes, strettos, record = woven
    all_notes.extend(notes)
    for s in strettos:
        tracer.trace_decision(
            f"L2w Stretto bar {s.bar}: the subject sounded in v{s.lead} and, {s.delay} later, in "
            f"v{s.follower}")
    for line in record.variations:
        tracer.trace_decision(line)
    return strettos, record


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
