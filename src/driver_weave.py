"""The woven body's substitute-on-refuse loop, split out of ``driver`` (M008).

The woven 3-voice sinfonia (``weave.weave_realise``) honestly refuses a subject whose complex does not
admit the seed's itinerary; the loop then substitutes the next pool subject against the same plan
(operator ruling 2026-08-31).

The weave also returns the strettos its search DEPLOYED (``weave.weave_deployed``, nvoice_parts.md S10.6
item 150): only the search knows whether a planned stretto sounded or was substituted plainly, so the
loop traces them and ``sounded_strettos`` writes their parts onto the plan's entries for the mix.
"""
import dataclasses
import logging

from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_part_homes import PartHomes
from common.domain_plan import GRAIL_DEVICE_TREATMENTS
from common.domain_realisation_entry import WovenRecord
from composition_model.base import CompositionModel
from driver_pipeline import _draw_pair, cadence_notes
from planner.part_home_draw import draw_part_homes
from tracer import Tracer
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


def _weave_body_substituting(
    *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair,
    scoring: Scoring, model: CompositionModel, all_notes: list[Note], tracer: Tracer,
) -> tuple[GeneratedSubjectPair, tuple[DeployedStretto, ...], WovenRecord]:
    """Weave the body, SUBSTITUTING the next pool subject when the weaver honestly refuses the current
    one (operator ruling 2026-08-31: ~40% of the certified triples do not admit a given seed's weave
    itinerary). The plan is FORM -- the entry schedule, key journey and arc -- so it is REUSED across
    the substitution (the weaver reads material from the complex, and a planned device it cannot
    deploy it substitutes plainly); only the drawn MATERIAL advances, via the brief's ``draw_offset``.
    The first pair (offset 0) is tried as passed; on a ``None`` refuse
    the loop re-draws ``pool[(seed+k)%len]`` and re-weaves, until one assembles or the pool is
    exhausted (the honest refuse, now automated instead of a bare 'choose another seed').

    A draw whose weave MATERIAL (``weave_complex.pair_material``) already refused is not woven again:
    the pool's answer-clean walk (``subject_source_dcp_select._select_row``) lands several draw offsets
    on one row, and the weave is deterministic (A005), so the same material against the same plan and
    scoring can only refuse again (finding #0376: seed 7 drew one subject at offsets 0, 1 and 2).

    Returns the pair that PLAYED -- the substitute when one was drawn -- and traces each substitution,
    so the piece names the subject it actually sounds (the ``L1 Subject`` line, the .brief's
    ``drawn_subject``). With it, the strettos the weave DEPLOYED, in bar order (``weave.weave_deployed``,
    design item 150), each traced as one ``L2w Stretto`` line: the notes carry no role, so this record
    is the only word on which parts sounded a planned stretto, and the mix reads it
    (``sounded_strettos`` writes it onto the plan's ``EntrySpec.sounding_parts``). Third, the woven body's
    REALISATION RECORD (``common.domain_realisation_entry.WovenRecord``, plan_fidelity_spec.md S4), which the driver
    hands to the final-surface fidelity attestation (``driver_woven_attest``).

    THE REUSE IS NOT "PAIR-INVARIANT", WHICH THIS DOCSTRING USED TO CLAIM (measured 2026-09-22).
    What the FRAME fixes is narrower than that, and it is what makes the reuse sound. Over the real
    ``4-4_1bar_bar_3v`` pool of 391 subjects: the subject SPAN is 1 whole note in 391 of 391 and
    ``invertible_at`` is [8, 10, 12] in 391 of 391 -- so ``entry_bars``, ``body_bars`` and the whole
    entry schedule ARE invariant, which is the part the weave leans on. FIVE facts are not:
    ``answer_type`` 203 real / 188 tonal, note count 6-11, stretto offsets present in 66, inversion
    stretto offsets in 57, mode 241 major / 150 minor.

    Of the four ``EntrySpec`` fields the woven path actually reads -- ``bar``, ``lead_voice``,
    ``local_key``, ``treatment`` -- two are frame-fixed and two are not:

    * ``treatment`` descends from ``pair.stretto_offsets`` (``entry_planner_treatment``), which only
      66 of 391 subjects carry. A plan built on a stretto-rich subject can therefore schedule a
      stretto the substitute cannot deliver. This one is HANDLED: ``weaver_station`` substitutes the
      next feasible option and never refuses a piece for a device, so it degrades to a plain
      statement.
    * ``local_key`` descends from ``pair.answer_type`` (``entry_planner_answer.exposition_key``) and
      is STALE after a substitution that crosses the real/tonal line -- 2 of 5 measured seeds. It is
      harmless only by coincidence: ``exposition_key`` keys the answer to the dominant for BOTH real
      and tonal, and ``"octave"`` never reaches this path (it is set only by ``_pair_from_subject``
      for the SOLO/canon route and by ``inversion_counter``). The day an octave or subdominant
      answer reaches a woven genre, that coincidence stops holding and this becomes a wrong key.

    The residue that is NOT harmless: ``EntrySpec.key_windows`` is pair-derived the same way and
    still feeds the HARMONIC GRID (``harmonic_planner_answer``), so a plan built on a tonal subject
    splits the answer's bar (home for an eighth, then dominant) even when a real-answer subject
    sounds, and the reverse. About an eighth-note of accompanying harmony under one entry. Re-deriving
    the answer fields per substitution, or refusing a substitute whose ``answer_type`` differs from
    the plan's, are both design changes with real cost -- the second halves an already-thin pool --
    so neither is done here."""
    # The parts' DRAWN homes, once per piece on the seed (T1d.1, nvoice_parts.md S3.1/S3.4): a substitute below
    # re-draws the material (`draw_offset`), never the homes. Empty -- and untraced -- on every formation that
    # draws none.
    homes: PartHomes = draw_part_homes(scoring=scoring, seed=brief.seed)
    stamps: tuple[WovenStamp, ...] = interior_stamps(plan=plan, brief=brief, scoring=scoring)
    for home in homes.homes:
        tracer.trace_decision(f"L2w Home part {home.part}: centre {home.centre}, window {home.window} (drawn)")
    refused: set[tuple] = set()
    for attempt in range(_WEAVE_SUBSTITUTION_CAP):
        material: tuple = pair_material(pair)
        repeat: bool = material in refused
        if repeat:
            _logger.info(
                "weave: the subject at draw_offset %d repeats one that already refused the "
                "itinerary; not woven again (the weave is deterministic)", attempt)
        woven: tuple[list[Note], tuple[DeployedStretto, ...], WovenRecord] | None = (
            None if repeat else weave_realise.realise_notes(pair=pair, scoring=scoring, plan=plan, homes=homes,
                                                            stamps=stamps))
        if woven is None:
            _logger.info("weave: draw_offset %d (subject %s) refused the itinerary", attempt, pair.source_stem)
            refused.add(material)
            pair = _draw_pair(
                model=model, brief=dataclasses.replace(brief, draw_offset=attempt + 1), tracer=tracer)
            assert pair is not None, "the imitative model always draws a pair on the woven path"
            continue
        if attempt:
            _logger.info(
                "weave: the draw-offset-0 subject refused the itinerary; substituted the subject "
                "at draw_offset %d (form reused, material advanced)", attempt)
        notes, strettos, record = woven
        all_notes.extend(notes)
        for s in strettos:
            tracer.trace_decision(
                f"L2w Stretto bar {s.bar}: the subject sounded in v{s.lead} and, {s.delay} later, in "
                f"v{s.follower}")
        return pair, strettos, record
    assert False, (
        f"weave: no subject in the frame's pool admits the itinerary for seed {brief.seed} within "
        f"{_WEAVE_SUBSTITUTION_CAP} substitutions -- the frame needs weave-admissible subjects, or "
        f"choose another seed")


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


def sounded_strettos(plan: FormalPlan, strettos: tuple[DeployedStretto, ...]) -> FormalPlan:
    """The plan with each DEPLOYED woven stretto's parts written onto its planned entry (design item 150):
    that entry's ``sounding_parts`` becomes ``(lead, follower)``, the parts that actually sounded the subject,
    which the mix's lead timeline and subject-statement exemption read in place of the PLANNED
    ``lead_voice``. Every other entry is unchanged, and no stretto returns ``plan`` itself.

    A recorded stretto must land on exactly one entry the plan scheduled as a stretto at its bar: the weave
    substitutes a planned device it cannot deploy, but it never deploys one the plan did not schedule, so a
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
