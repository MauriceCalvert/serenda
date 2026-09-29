"""Shared isolation fixture for the annotation tests (annotation.md S4/S5/S8).

An 8-bar invention with a modulation, an inverted development entry, a
fragmenting episode and a final PAC -- hand-built (no CP-SAT pipeline) and
reused by annotation_build_test and the validator's reject fixtures. Lifted
out of annotation_build_test for M008 (finding #0168); NOT a `_test.py`
module, so pytest does not collect it (pytest.ini python_files).
"""

from fractions import Fraction

from annotation.annotation_build import build_annotation
from annotation.model import Annotation
from annotation.provenance import Provenance, brief_hash
from common.domain import FormalPlan, ResolvedBrief
from common.formation_load import load_formation
from common.testing.dto_builders import (
    a_arc,
    a_brief,
    a_cadence_spec,
    a_entry_spec,
    a_episode_spec,
    a_grid,
    a_note,
    a_plan,
    a_slot,
)
from scorer.evaluation_scorer import PieceScores

_f = Fraction


def sample_plan() -> FormalPlan:
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(2), local_key="C"),
        a_slot(start=_f(2), end=_f(4), local_key="G", numeral="V"),
        a_slot(start=_f(4), end=_f(6), local_key="Am", numeral="i"),
        a_slot(start=_f(6), end=_f(8), local_key="C", numeral="I"),
    ))
    return a_plan(
        total_bars=8,
        entries=[
            a_entry_spec(bar=1, local_key="C", lead_voice=0, treatment="statement", entry_bars=2),
            a_entry_spec(bar=3, local_key="G", lead_voice=1, treatment="inversion", entry_bars=2),
        ],
        episodes=[a_episode_spec(start_bar=5, bars=2, from_key="Am", to_key="C",
                                 lead_voice=0, fragmentation_schedule=(3, 2))],
        cadences=[a_cadence_spec(bar=7, cadence_type="PAC", local_key="C", bars=2)],
        arc=a_arc(climax_bar=5, tension_curve=[0.2, 0.3, 0.5, 0.6, 0.9, 0.7, 0.4, 0.3]),
        harmonic_grid=grid,
    )


def sample_brief() -> ResolvedBrief:
    return a_brief(genre="invention", affect="Freude", home_key="C",
                   composition_model="imitative")


def sample_scores() -> PieceScores:
    return PieceScores(
        hard_fault_count=1, smoothness=0.2195, smoothness_by_voice=(0.1049, 0.3943),
        mean_interval_st=5.2285, harmonic_quality=0.6904, key_correlation=0.7173,
        tension_dtw=1.2345,
    )


def build_sample_annotation(*, plan: FormalPlan | None = None) -> Annotation:
    """The sample annotation, built from *plan* (default `sample_plan()`) -- a fixture that bends
    only the grid (the W3 seam-grade pivots) passes its own plan and keeps everything else."""
    brief = sample_brief()
    notes = [a_note(pitch=72, onset=_f(0), voice=0), a_note(pitch=48, onset=_f(0), voice=1)]
    prov = Provenance(seed=13, gen_commit="4d0219a", brief_hash=brief_hash(brief),
                      date="MMXXVI-07-08")
    return build_annotation(
        plan=sample_plan() if plan is None else plan, brief=brief, scores=sample_scores(),
        notes=notes, tempo_bpm=96, span_marks=(), provenance=prov,
        formation=load_formation("keyboard_2"),   # the invention's default binding (data/formations/_defaults.yaml)
    )
