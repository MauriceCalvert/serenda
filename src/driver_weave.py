"""The woven body's subject and weave, split out of ``driver`` (M008).

The woven piece takes the first subject the planner can plan AND whose certificate covers that plan (``plannable``;
his R17, 2026-10-05: every subject is planned on its own; plan_execute.md S4.2: certified before it is taken), and
weaves it once (``weave_body``): the weave is an executor that never refuses a certified subject (plan_execute.md S2,
S7.3), so nothing is substituted after it -- a weave that cannot complete asserts, a defect of the plan or its facts.

The weave also returns the strettos it deployed (``weave.weave_deployed``, nvoice_parts.md S10.6 item 150).
The trace and mix read the parts of the chosen certified block.
"""
import dataclasses
import logging

from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_part_homes import PartHomes
from common.domain_plan import GRAIL_DEVICE_TREATMENTS
from common.domain_realisation_entry import WovenRecord
from composition_model.base import CompositionModel
from driver_weave_attempt import Certify, Replan, Woven, _own_plan, _redraw, weave_against
from subject_draw_exhaustion import SubjectPoolExhausted
from driver_prize_frames import refuse_frame
from tracer import Tracer
from tracer_recording import RecordingTracer
from weave.weave_deployed import DeployedStretto

_logger: logging.Logger = logging.getLogger(__name__)

# How far the CERTIFIED walk ranks through the pool for a subject whose certificate covers its own plan (``plannable``
# with *certify*): set above any frame's consort+arch pool, so it is reached only when the WHOLE pool fails the seed's
# plan (a genuine refusal, "choose another seed"); a finite eligible pool stops the walk sooner. Measured
# 2026-10-11 (plan_execute.md S7.3.1): seeds walked 0-36 subjects to a certified one.
_CERTIFIED_WALK_CAP: int = 256
# How many subjects `first_plannable` asks the planner for before it refuses the SEED. Measured 2026-10-06 (fugue4 and
# organ_trio, seeds 1-24, plan_fidelity_spec.md S21): a seed the planner can plan finds its first plannable subject at
# draw offset 0 or 1 (39 of 39); a seed it cannot (9) plans no subject within 40 -- its key journey holds no
# development, whatever the subject. Eight times the measured reach refuses such a seed in seconds, not minutes.
_PLAN_WALK_CAP: int = 8


def weave_body(*, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair, scoring: Scoring,
               all_notes: list[Note], tracer: Tracer, woven: Woven | None = None) -> tuple[tuple[DeployedStretto, ...], WovenRecord]:
    """Weave the body of *pair*, the certified subject ``plannable`` took, against its own *plan*; its notes are added
    to *all_notes*. Returns the strettos the weave DEPLOYED, in bar order (``weave.weave_deployed``, design item 150),
    each traced as one ``L2w Stretto`` line (the mix reads them through ``sounded_strettos``), and the woven body's
    REALISATION RECORD (plan_fidelity_spec.md S4) for the fidelity attestation (``driver_woven_attest``)."""
    # The parts' DRAWN homes, the PLAN's (his R16: drawn once on the seed where the plan is finalised; T1d.1,
    # nvoice_parts.md S3.1/S3.4). Empty -- and untraced -- on every formation that draws none.
    homes: PartHomes = plan.part_homes
    for home in homes.homes:
        tracer.trace_decision(f"L2w Home part {home.part}: centre {home.centre}, window {home.window} (drawn)")
    if woven is None:
        woven = weave_against(pair=pair, plan=plan, brief=brief, scoring=scoring, homes=homes)
    return _traced(woven, all_notes, tracer)


def plannable(*, brief: ResolvedBrief, pair: GeneratedSubjectPair, replan: Replan, model: CompositionModel,
              tracer: Tracer, certify: Certify | None = None) -> tuple[GeneratedSubjectPair, FormalPlan, int] | None:
    """A woven piece's first subject the PLANNER can plan, its plan and its draw offset, from the drawn *pair* on:
    the drawn subject is draw 0, and a subject the planner refuses is refused whichever draw it is (measured
    2026-10-06: the spread seed start gave fugue4 C 1 a first subject its development draw cannot place). The plan
    that plans is traced as compose always traced it -- recorded, then replayed in order -- and a refused one
    states nothing. With *certify* (`driver_weave_attempt.certify`) a subject is taken only where its plan's
    certificate covers every fixed station (plan_execute.md S4.2): one that does not is refused as a planner refusal
    is, its reason logged, and the walk ranks on through the pool (`_CERTIFIED_WALK_CAP`): certification is the
    subject's, never the form's. None when no subject in the measured reach plans (`_PLAN_WALK_CAP`): the FORM cannot
    be planned (`driver_route`)."""
    planned: bool = False
    limit: int = 1 if brief.subject_stem else (_CERTIFIED_WALK_CAP if certify is not None else _PLAN_WALK_CAP)
    for offset in range(limit):
        if offset == _PLAN_WALK_CAP and not planned:
            return None                         # the FORM: no subject in the measured reach plans (`_PLAN_WALK_CAP`)
        if offset:
            try:  # lawcheck: L001 a finite eligible subject pool can end before the bounded planner walk
                pair = _redraw(brief=brief, model=model, offset=offset, tracer=tracer)
            except SubjectPoolExhausted as error:
                if certify is None:
                    refuse_frame(str(error))
                _logger.info("%s", error)
                break
        recorded: RecordingTracer = RecordingTracer()
        plan: FormalPlan | None = _own_plan(replan=replan, pair=pair, tracer=recorded)
        planned = planned or plan is not None
        why: str | None = None
        if plan is not None and certify is not None:
            plan, why = certify(pair=pair, plan=plan)
        if why is not None:
            _logger.warning("weave: draw_offset %d (subject %s) is not certified: %s", offset, pair.source_stem, why)
        assert why is None or not brief.subject_stem, f"pinned subject {brief.subject_stem} is not certified: {why}"
        if plan is not None and why is None:
            recorded.replay(tracer)
            return pair, plan, offset
    if planned:
        refuse_frame(f"weave: no eligible subject was certified within {_CERTIFIED_WALK_CAP} draws for seed "
                     f"{brief.seed}. Every plannable subject leaves a station with no candidate -- choose another seed.")
    return None


def form_refusal(brief: ResolvedBrief) -> str:
    """The refusal of a seed whose FORM no subject can plan, on whatever route it walks."""
    return (
        f"weave: the planner refuses the first {_PLAN_WALK_CAP} subjects for seed {brief.seed} on the route "
        f"{'-'.join(brief.subject_key_path)} -- a seed whose FORM cannot be planned whatever the subject: its key areas "
        f"seat no development walk the grammar draws. The planner's own reasons (each subject's development draw "
        f"refusal: the areas and the rejected conditions) are logged above by driver_weave_attempt; choose another seed")


def walks_subjects(*, brief: ResolvedBrief, pair: GeneratedSubjectPair | None) -> bool:
    """Whether a BLOCK-path piece walks the pool on a planner refusal (plan_execute.md S7.4.1 (C); the operator's
    "if a subject is implausible, try another", 2026-10-10): an imitative piece whose subject the pool DREW. A pinned
    `subject_stem` names one exact row and is refused, never walked (a pin is an instruction); a Form that draws no
    subject, or draws it some other way, plans its one pair as before."""
    return brief.composition_model == "imitative" and pair is not None and not brief.subject_stem


def block_refusal(brief: ResolvedBrief) -> str:
    """The refusal of a block-path seed whose first `_PLAN_WALK_CAP` pool subjects the planner all refuses."""
    return (
        f"plan walk: the planner refuses the first {_PLAN_WALK_CAP} subjects for seed {brief.seed} ({brief.genre}, "
        f"{brief.home_key}) -- each refusal (an entry no grid seat carries free of checker ERRORs, an episode seam left "
        f"untreated, plan_execute.md S7.4.1) is logged above by driver_weave_attempt; choose another seed")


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
