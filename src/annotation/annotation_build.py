"""The annotation builder (annotation.md S3, S10): one pure function of the
plan, brief, scores and note stream.

It never feeds back into composition; it only reports the plan. Deterministic
(A005) and pure apart from reading its arguments (A008): the same inputs always
build the same annotation, so an annotated score is reproducible run-to-run.
"""

from theory.artefact_detect import DetectedArtefact, detect
from annotation import build_header, build_running, tonal, tonal_bands
from annotation.model import Annotation, Artefact
from annotation.provenance import Provenance
from common.domain import FormalPlan, Note, ResolvedBrief
from common.domain_formation import Formation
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
    formation: Formation | None,
) -> Annotation:
    """Build the whole annotation from the composed piece's inputs (S10). *formation* is the scoring's
    (`Scoring.formation`): the words and the thematic lead read its parts (nvoice_parts.md S10.6 items 87-88)."""
    assert formation is not None, (
        "the annotation names parts by the piece's FORMATION (Scoring.formation, set by "
        "driver_scoring.scoring_from_formation), and this scoring carries none -- give a test scoring its "
        "shipped formation")
    key_areas: tuple[tuple[int, str], ...] = tonal.key_area_timeline(plan, brief)
    region_spans: tuple[tuple[int, int], ...] = tonal.regions(key_areas, plan.total_bars)
    tension: tuple[float, ...] = tonal.sample_tension(plan.arc, region_spans)
    header = build_header.build_header(
        plan=plan, brief=brief, scores=scores, notes=notes, tempo_bpm=tempo_bpm,
        provenance=provenance, key_areas=key_areas, tension_arc=tension,
        region_count=len(region_spans), formation=formation,
    )
    marks, spans = build_running.build_marks_spans(
        plan=plan, brief=brief, notes=notes, span_marks=span_marks,
        key_areas=key_areas, formation=formation,
    )
    return Annotation(
        header=header, marks=marks, spans=spans,
        keys=tonal_bands.key_bands(grid=plan.harmonic_grid),
        chords=tonal_bands.chord_bands(grid=plan.harmonic_grid),
        artefacts=_artefact_labels(notes=notes, plan=plan),
    )


def _artefact_labels(*, notes: list[Note], plan: FormalPlan) -> tuple[Artefact, ...]:
    """The observed dissonance artefacts as IR labels.

    The detector lives in `theory.artefact_detect` because the artefact vocabulary is a closed
    GEOMETRY shared with corpus measurement, not an annotation concern; this function is only
    the adapter onto the IR. Reading it here keeps `build_annotation` a pure function of its
    arguments (A008) -- the detector alters nothing and returns the same tuple for the same
    notes and grid."""
    found: tuple[DetectedArtefact, ...] = detect(notes=notes, grid=plan.harmonic_grid)
    return tuple(
        Artefact(voice=a.voice, start=a.onset, end=a.onset + a.duration, text=a.kind)
        for a in found
    )
