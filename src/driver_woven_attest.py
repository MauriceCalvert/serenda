# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The woven piece's FINAL-SURFACE fidelity attestation (output/fortspinnung/plan_fidelity_spec.md S7), run by the
driver after the wind breaths (``apply_breaths``), on the notes the checker and the writers read.

It builds the checks' one input (``driver_woven_input.fidelity_input``: the record, the breath's edits, the
recomputed cadence notes). Then every family's checks run -- the checker's (``checker.woven_fidelity``), the two that reuse the engine's own functions
(``weave.weave_fidelity_spelling``, ``weave.weave_fidelity_register``), the plan-time contract and the played pair's
agreement with the plan (``planner.woven_plan_contract``, ``planner.plan_pair_agreement``) -- and each breach is TRACED as one ``L2a Fidelity BREACH`` line: REPORT mode -- nothing
asserts until the operator rules R1-R23 (spec S11), so the notes are untouched either way.
"""
from collections.abc import Sequence

from checker.woven_fidelity import woven_breaches
from checker.woven_harmony_fidelity import grid_report
from checker.woven_fidelity_types import FidelityBreach, FidelityInput
from common.domain import FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_part_homes import PartHomes
from common.domain_realisation_entry import WovenRecord
from driver_woven_input import fidelity_input
from planner.part_home_draw import draw_part_homes
from planner.plan_pair_agreement import plan_pair_breaches
from planner.woven_plan_contract import woven_plan_breaches
from tracer import Tracer
from weave.weave_fidelity_register import register_breaches
from weave.weave_fidelity_spelling import spelling_breaches
from weave.weave_register import complex_from_scoring


def attest_woven(*, plan: FormalPlan, pair: GeneratedSubjectPair, record: WovenRecord, pre_breath: Sequence[Note],
                 notes: Sequence[Note], brief: ResolvedBrief, scoring: Scoring, tracer: Tracer) -> list[FidelityBreach]:
    """Every fidelity breach of the final woven surface, each traced (module docstring); the notes are not touched."""
    inp: FidelityInput = fidelity_input(plan=plan, pair=pair, record=record, pre_breath=pre_breath, notes=notes,
                                        brief=brief, scoring=scoring)
    homes: PartHomes = draw_part_homes(scoring=scoring, seed=brief.seed)
    breaches: list[FidelityBreach] = (
        woven_breaches(inp) + grid_report(inp, brief.metre, scoring.voice_compass()) + spelling_breaches(inp)
        + register_breaches(inp, cx=complex_from_scoring(pair=pair, scoring=scoring, homes=homes), homes=homes)
        + woven_plan_breaches(plan, brief, scoring=scoring) + plan_pair_breaches(plan, brief, pair))
    for breach in breaches:
        tracer.trace_decision(breach.line)
    return breaches
