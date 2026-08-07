"""The annotation builder (annotation.md S3, S10): one pure function of the
plan, brief, scores and note stream.

It never feeds back into composition; it only reports the plan. Deterministic
(A005) and pure apart from reading its arguments (A008): the same inputs always
build the same annotation, so an annotated score is reproducible run-to-run.
"""

from annotation import build_header, build_running, tonal, tonal_bands
from annotation.model import Annotation
from annotation.provenance import Provenance
from common.domain import FormalPlan, Note, ResolvedBrief
from scorer.evaluation_scorer import PieceScores


def build_annotation(
    *,
    plan: FormalPlan,
    brief: ResolvedBrief,
    scores: PieceScores,
    notes: list[Note],
    tempo_bpm: int,
    span_marks: tuple[int, ...],
    provenance: Provenance,
) -> Annotation:
    """Build the whole annotation from the composed piece's inputs (S10)."""
    key_areas: tuple[tuple[int, str], ...] = tonal.key_area_timeline(plan, brief)
    region_spans: tuple[tuple[int, int], ...] = tonal.regions(key_areas, plan.total_bars)
    tension: tuple[float, ...] = tonal.sample_tension(plan.arc, region_spans)
    header = build_header.build_header(
        plan=plan, brief=brief, scores=scores, notes=notes, tempo_bpm=tempo_bpm,
        provenance=provenance, key_areas=key_areas, tension_arc=tension,
        region_count=len(region_spans),
    )
    marks, spans = build_running.build_marks_spans(
        plan=plan, brief=brief, notes=notes, span_marks=span_marks,
        key_areas=key_areas,
    )
    return Annotation(
        header=header, marks=marks, spans=spans,
        keys=tonal_bands.key_bands(grid=plan.harmonic_grid),
        chords=tonal_bands.chord_bands(grid=plan.harmonic_grid),
    )
