# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Driver entry point for the woven sinfonia surface (weave_realizer_wiring S4.4).

This module keeps the pieces of the wiring that are true-to-design and reusable: the register
adapter (S4.1/S4.2, ``weave_register.complex_from_scoring``), the grammar-rest FRAGMENTATION
(design nvoice_weave_realizer Step 4 -- the register-graded chop, bass shortest, that turns a
continuous block into breathing cells; measured to reproduce the mined cell/rest grammar), and the
final deployment gate (the trio's compass and counterpoint, refuse-not-clamp, L030).

The SCHEDULER that lays the raw surface is ``weaver.weave`` -- the plan-driven imitative weave engine
(weaver_implementation_plan.md). It generalises the ear-approved ``weave_plan.compose_example_a``
itinerary to any seed by certification transport: the plan gives the FORM (entry schedule, key
journey, body length), the complex gives the MATERIAL (seats, dwells, cells, ficta, stretto delays).
It replaces the DISCARDED arrange-only scheduler (2026-08-30), whose rearrangement of one static
complex into the same ascending episode every third bar was the inert monotony
nvoice_weave_grammar.md S3.3 predicted and the operator's ear confirmed -- ``weaver`` instead varies
the material (answer / inversion / stretto / voice-exchanged episodic cells) and directs each line.
The final cadence is NOT laid here (design point 6): the woven surface is the BODY only.
"""
import logging
from fractions import Fraction

from common.domain import FormalPlan, GeneratedSubjectPair, Note, Scoring
from common.domain_part_homes import PartHomes
from common.domain_realisation_entry import WovenRecord
from weave.weave_record_body import woven_record
from weave.weave_complex import WeaveComplex
from weave.weave_deployed import DeployedStretto, WovenBody
from weave.weave_gate import gate_faults, relaxed_kinds
from weave.weave_home_median import body_outliers
from weave.weave_leading_tone import dropped_slots
from weave.weave_note import to_notes
from weave.weave_register import complex_from_scoring, planned_apex
from weave.weave_role_census import role_census
from weave.weave_register_check import apex_perforations
from weave.weave_rest_pass import grammar_rest_pass
from weave.weave_stamp import WovenStamp, stamp_spans
from weave.weaver import weave
from weave.weave_veto import veto_faults
from weave.weave_walk_faults import FaultReader, is_hard
from weave.weave_walk_record import walked_body

_logger: logging.Logger = logging.getLogger(__name__)


def _raw_surface(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...] = ()) -> WovenBody:
    """Lay the raw (pre-fragmentation) woven body for ``plan`` against ``cx``: the plan-driven
    ``weaver.weave`` itinerary (weaver_implementation_plan.md) -- its surface, and the strettos the
    executor deployed in it. The fragmentation and gate below then breathe and certify the surface."""
    return weave(cx=cx, plan=plan, stamps=stamps)


def _warn_perforations(*, cx: WeaveComplex, plan: FormalPlan) -> None:
    """Warn (never gate) when a chosen subject's line has a huge composed excursion that perforates
    the register plan in every voice (the operator's ruling, 2026-08-31): it will sound above the
    arch wherever it is deployed, and the operator wants to SEE that when he picks such a subject."""
    apex: dict[int, int] = planned_apex(cx=cx, register_apex=plan.arc.register_apex)
    for perf in apex_perforations(cx=cx, apex=apex):
        _logger.warning(
            "register: %s perforates the arch by +%d semitones in every voice (best position v%d, "
            "%s) -- a huge composed excursion; it will sound above the register plan (accepted, not "
            "a fault)", perf.line, perf.excess, perf.voice, cx.key)


def _gate_woven(*, cx: WeaveComplex, woven: list, stamps: tuple[WovenStamp, ...]) -> None:
    """The woven body's final gate (the march's): the block gate's hard kinds and the veto."""
    faults = gate_faults(notes=to_notes(woven, cx.key), metre=cx.metre, compass=cx.compass,   # the block gate's
                         relaxed=relaxed_kinds(), cadences=stamp_spans(stamps))
    assert not faults, (
        f"woven sinfonia not clean after the rest pass: {[(f.kind, str(f.onset)) for f in faults]}")
    vetoed = veto_faults(notes=to_notes(woven, cx.key), metre=cx.metre, veto=cx.veto)
    assert not vetoed, (
        f"woven sinfonia: a vetoed pair of players fuses or collides after the rest pass: {vetoed} -- the "
        f"search's gate admits no such block and neither the demud nor the rest pass keeps an edit that makes one "
        f"(weave_veto, stage M4), so the window gate and the whole surface disagree (L030)")


def _gate_walked(*, cx: WeaveComplex, woven: list, stamps: tuple[WovenStamp, ...]) -> None:
    """A WALKED body's final gate (design_fortspinnung.md S8.13.18, his rulings 2026-10-07): only the HARD faults by the
    checker's own verdict (``weave_walk_faults``, ``checker.fault_cost``; the veto's reach hits) -- the walked episodes
    carry their costs, traced, never vetoed."""
    hard = [f for f in FaultReader(cx=cx, spans=stamp_spans(stamps)).faults(to_notes(woven, cx.key)) if is_hard(f)]
    assert not hard, (
        f"walked sinfonia: a HARD fault after the rest pass: {sorted(hard, key=str)[:6]} -- every walked episode and "
        f"every woven block is gated on it, so the window gates and the whole surface disagree (L030)")


def realise_notes(
    *, pair: GeneratedSubjectPair, scoring: Scoring, plan: FormalPlan, homes: PartHomes,
    stamps: tuple[WovenStamp, ...] = (), close: tuple[Note, ...] = (),
) -> tuple[list[Note], tuple[DeployedStretto, ...], WovenRecord]:
    """The woven sinfonia Note surface: the (rebuilt) scheduler's raw surface, fragmented by the
    grammar-rest pass, gated at the trio's compass, refused on any hard fault -- returned with the
    planned strettos the weave DEPLOYED (``weave_deployed``: which parts sounded the subject, the
    record the mix reads through the plan, docs/Tier3_Design/nvoice_parts.md S10.6 item 150; the
    rest pass breathes notes and moves no part's role) and the body's REALISATION RECORD (``weave_record_body``,
    plan_fidelity_spec.md S4: every entry, stamp and episode row, every edit, the rested body). Nothing here refuses
    a subject: the subject's certificate was read before it was taken (``driver_weave.plannable``), so a refusal below
    is a defect of the plan or of a fact (plan_execute.md S2). ``stamps`` are the plan's interior
    cadences (``weave_stamp``), placed by the weave and returned in the surface; ``close`` the final cadence's notes,
    read (never placed) by a plan whose episodes walk, as its last episode's aim (``driver_weave_attempt.final_close``)."""
    cx = complex_from_scoring(pair=pair, scoring=scoring, homes=homes)
    _warn_perforations(cx=cx, plan=plan)
    body: WovenBody = _raw_surface(cx=cx, plan=plan, stamps=stamps)
    # The placed interior cadences ride in the surface, never clipped (weave_rest_pass): the breaths and the gate judge
    # the texture that sounds, and the cadence stage stamps only the final.
    woven = grammar_rest_pass(cx=cx, placed=body.surface)
    record: WovenRecord = woven_record(body=body, rested=woven, plan=plan, bar=Fraction(cx.metre[0], cx.metre[1]))
    if plan.episode_idiom:  # every planned episode WALKS (design_fortspinnung.md S8.13): runs over a walking bass
        walked = walked_body(cx=cx, plan=plan, surface=woven, record=record, spans=stamp_spans(stamps), close=close)
        assert walked is not None, (
            f"walked sinfonia {cx.key}: a walked episode is PLAN-EMPTY for this subject (design_fortspinnung.md "
            f"S8.13.5; the episode's own log line names it) -- the executor read every episode's opening as it laid the "
            f"block before it (weave_episode_check), so the walk's middle or landing is what the certificate and the "
            f"seams' register did not vouch for (plan_execute.md S7.3.1): fix that fact, never substitute a subject")
        woven, record = walked
        _gate_walked(cx=cx, woven=woven, stamps=stamps)
    else:
        _gate_woven(cx=cx, woven=woven, stamps=stamps)
    unled = dropped_slots(notes=to_notes(woven, cx.key), grid=plan.harmonic_grid)
    assert not unled, (
        f"woven sinfonia: a minor dominant sounds no leading tone after the rest pass: {sorted(unled)} -- the search's "
        f"gate admits no such block (his R23, weave_leading_tone), so the window gate and the whole surface disagree (L030)")
    drift = body_outliers(notes=woven, plan=plan, homes=homes, bar=Fraction(cx.metre[0], cx.metre[1]))
    assert not drift, (
        f"woven sinfonia {cx.key}: a drawn part's body median leaves its home window {drift} (his R16) -- the "
        f"executor seats each part home before join (weave_place.home_seat) and steers its running median "
        f"(weave_home_steer), so a median outside the window is a defect of those facts, never a reason to "
        f"substitute the subject (plan_execute.md S7.3)")
    _logger.info("weave roles (share of each part's sounding time by source): %s", role_census(woven))
    return to_notes(woven, cx.key), body.strettos, record

