"""The front of the per-candidate accept/reject cascade: setup, answer +
dud filter, and the CS1 / pair-quality gate.

Split out of ``subject_generator.generate`` (M008); the tail of the cascade
(CS2, finalise, and the ``_try_candidate`` orchestrator) lives in
``generate_candidate_assembly``. These helpers take the frozen ``_SeedContext``
and return explicit values (or None to REJECT), so the inline control flow and
the shared-rng draw order are preserved exactly. No monkeypatched module state.

Logging stays on the original ``subject_generator.generate`` logger name so the
split moves no diagnostic record to a new logger.
"""

import logging
from fractions import Fraction

from subject_generator.answer_generator import generate_answer
from common.domain import (
    ContinuationCandidate,
    ResolvedBrief,
    SubjectZones,
)
from subject_generator.cells import (
    CellCatalogue,
    build_cell_catalogue,
)
from subject_generator.countersubject import (
    double_counterpoint_dud_beats,
    generate_countersubject,
)
from theory.harmony import answer_pitch_levels
from theory.metre import build_onset_list
from subject_generator.objective import (
    PairQualityScore,
    score_pair_quality,
)
from theory.rhythm_shape import _has_duration_run
from subject_generator.solver import FixedVoice
from subject_generator.zones import compute_zone_boundaries

from subject_generator.generate_seed_context import _SeedContext


# The cascade logs on the facade's logger name so the split does not move any
# record to a new logger (a caplog test pins the facade logger by name).
_LOGGER_NAME: str = "subject_generator.generate"
_logger: logging.Logger = logging.getLogger(_LOGGER_NAME)


def _detect_answer_type(
    degrees: list[int],
    opening_degree: int,
) -> str:
    """Determine whether the subject requires a tonal or real answer."""
    if opening_degree == 1:
        boundary_region: frozenset[int] = frozenset({5, 6, 7})
    else:
        boundary_region = frozenset({1, 2, 3, 4})
    for deg in degrees:
        if deg in boundary_region:
            return "tonal"
    return "real"


def _cand_setup(
    cand: ContinuationCandidate,
    brief: ResolvedBrief,
) -> tuple[SubjectZones, list[int], list[Fraction], FixedVoice] | None:
    """Phase-1 setup: zones, subject degrees/durations, the cross-zone
    duration-run reject, and the subject FixedVoice. Returns the tuple the
    answer phase needs, or None to REJECT (the cross-zone duration run)."""
    zones: SubjectZones = compute_zone_boundaries(
        km_notes=len(cand.km_degrees),
        fort_notes=len(cand.fort_degrees),
        kad_notes=len(cand.kad_degrees),
    )
    subject_degrees: list[int] = list(cand.km_degrees) + cand.fort_degrees + cand.kad_degrees
    subject_durations: list[Fraction] = (
        list(cand.km_durations) + list(cand.fort_rhythm) + list(cand.kad_rhythm)
    )
    # Reject cross-zone duration runs (individual zones pass but the
    # boundary creates a longer run than MAX_CONSECUTIVE_SAME_DURATION).
    if _has_duration_run(pattern=subject_durations):
        _logger.debug("  REJECTED: cross-zone duration run for subject %s", cand.km_degrees)
        return None
    subject_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
    fixed_subject: FixedVoice = FixedVoice(
        degrees=subject_degrees,
        durations=subject_durations,
        onsets=subject_onsets,
        distance=brief.inversion_distances[0],
        # #0028 ask 1: hand the CS solver the subject's realised
        # pitch-level contour so it couples at the realised surface
        # over the union of common offsets, not the attack-sampled %7
        # approximation -- a gesture head's CS now avoids the parallel
        # at solve time instead of being dropped by the statement walk.
        # GATED to gesture-born subjects: the plain enumerated heads
        # already solve a clean CS via the legacy gates, so leaving
        # them on the degree-class coupling keeps every non-gesture
        # subject byte-identical (the realised constraint only ever
        # rescues a gesture that would otherwise be dropped, never
        # churns a clean enumerated line).
        pitch_levels=(
            list(cand.pitch_levels) if cand.gesture is not None else []
        ),
    )
    return zones, subject_degrees, subject_durations, fixed_subject


def _cand_answer(
    cand: ContinuationCandidate,
    brief: ResolvedBrief,
    seed: int,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    fixed_subject: FixedVoice,
) -> tuple[str, list[int], list[Fraction], FixedVoice] | None:
    """Phase-4a answer generation + the #0056 double-counterpoint dud filter.
    Returns (answer_type, answer_degrees, answer_durations, fixed_answer), or
    None to REJECT (a strong beat where no CS degree is consonant with both)."""
    # Phase 4a: Answer generation.
    if brief.answer_interval == 8:
        answer_type: str = "octave"
    else:
        answer_type = _detect_answer_type(
            degrees=subject_degrees,
            opening_degree=brief.opening_degree,
        )
    answer_degrees, answer_durations = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_type=answer_type,
        opening_degree=brief.opening_degree,
        subject_modulates=brief.subject_modulates,
        answer_key_path=brief.answer_key_path,
        home_key=brief.home_key,
    )
    # #0056: the countersubject accompanies the ANSWER at the second
    # exposition entry, not only the subject. A CS solved against the
    # subject alone is single counterpoint; the tonally-mutated answer
    # then clangs against it on entry strong beats. Solve the CS as
    # DOUBLE counterpoint by handing it the answer as a SECOND fixed
    # voice (the solver's consonance gate and parallel guard iterate
    # all fixed voices; a soft coupling relaxes rather than emptying the
    # feasible set, unlike a hard answer-gate which exhausted the retry
    # budget). The answer shares the subject's rhythm so it aligns the
    # same way; its realised contour comes from the shared authority.
    answer_onsets: list[Fraction] = build_onset_list(durations=answer_durations)
    answer_pls: list[int] = (
        answer_pitch_levels(
            subject_degrees=subject_degrees,
            answer_degrees=answer_degrees,
            subject_pitch_levels=cand.pitch_levels,
        )
        if cand.gesture is not None else []
    )
    fixed_answer: FixedVoice = FixedVoice(
        degrees=answer_degrees,
        durations=answer_durations,
        onsets=answer_onsets,
        distance=brief.inversion_distances[0],
        # Mirror fixed_subject's #0028 gating: the realised-pitch
        # coupling (and the SELECTION-time realised-clean filter) is on
        # only for gesture-born subjects, so `coupled` stays True iff
        # the subject is coupled -- the enumerated path is unchanged
        # except for the new degree-class answer constraints.
        pitch_levels=answer_pls,
    )
    # #0056 dud filter: screen the (subject, answer) set for a strong
    # beat where NO CS degree is consonant with both (a forced clang no
    # CS can dodge). Cheap degree-class arithmetic -- runs before the
    # expensive CS solve, so a genuinely infeasible pair is dropped
    # without paying for a CP-SAT solve. Rare now that the Step 2 R014
    # relaxation no longer manufactures false duds; the DEBUG log keeps
    # it as an instrument (KEEP/DUD per candidate, with the offending
    # beat) when generation is traced.
    dud_beats: list[tuple[Fraction, list[int]]] = double_counterpoint_dud_beats(
        fixed_voices=[fixed_subject, fixed_answer],
        inversion_distances=brief.inversion_distances,
        mode=brief.mode,
        metre=brief.metre,
        span=sum(subject_durations),
    )
    gesture_tag: str = cand.gesture if cand.gesture is not None else "enum"
    if dud_beats:
        onset0, degs0 = dud_beats[0]
        _logger.debug(
            "DUD seed=%d head=%s gesture=%s: %d forced-clang beat(s); "
            "first @%s subj=%d ans=%d (no consonant CS)",
            seed, tuple(cand.km_degrees), gesture_tag, len(dud_beats),
            onset0, degs0[0], degs0[1],
        )
        return None
    _logger.debug(
        "KEEP seed=%d head=%s gesture=%s subj=%s ans=%s: "
        "double-counterpoint feasible",
        seed, tuple(cand.km_degrees), gesture_tag,
        tuple(subject_degrees), tuple(answer_degrees),
    )
    return answer_type, answer_degrees, answer_durations, fixed_answer


def _cand_cs1_gate(
    cand: ContinuationCandidate,
    ctx: _SeedContext,
    brief: ResolvedBrief,
    zones: SubjectZones,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    fixed_subject: FixedVoice,
    fixed_answer: FixedVoice,
) -> tuple[
    list[int], list[int], list[Fraction], str,
    dict[str, tuple[int, int]], CellCatalogue,
] | None:
    """Phase-4b CS1 solve as double counterpoint + the cell catalogue + the
    pair-quality gate. Returns (cs1_degrees, cs1_pitch_levels, cs1_durations,
    cs1_transform, zone_bounds, catalogue), or None to REJECT (CS1 infeasible,
    hard violations, or an unusable invention pair)."""
    # Phase 4b: CS1 generation as double counterpoint against subject + answer.
    cs1_gen: tuple[list[int], list[int], list[Fraction], str] | None = generate_countersubject(
        brief=brief,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        km_degrees=cand.km_degrees,
        km_durations=cand.km_durations,
        fixed_voices=[fixed_subject, fixed_answer],
        harmonic_slots=ctx.harmonic_slots,
        objective_weights=ctx.objective_weights,
        max_leap_diatonic=ctx.max_leap_diatonic,
        rng=ctx.rng,
        zones=zones,
        stretto_offset=cand.km_stretto_offset,
    )
    if cs1_gen is None:
        _logger.debug("  CS1 infeasible for subject %s, skipping", cand.km_degrees)
        return None
    cs1_degrees, cs1_pitch_levels, cs1_durations, cs1_transform = cs1_gen
    # Build cell catalogue with subject + CS1
    zone_bounds: dict[str, tuple[int, int]] = {
        "kopfmotiv": (0, zones.kopfmotiv_end),
        "fortspinnung": (zones.kopfmotiv_end, zones.fortspinnung_end),
        "kadenz": (zones.fortspinnung_end, zones.kadenz_end),
    }
    catalogue: CellCatalogue = build_cell_catalogue(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs1_degrees,
        cs_durations=cs1_durations,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries=zone_bounds,
    )
    # Pair quality gate
    pair_score: PairQualityScore = score_pair_quality(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs1_degrees,
        cs_durations=cs1_durations,
        brief=brief,
        harmonic_slots=ctx.harmonic_slots,
        cell_catalogue=catalogue,
    )
    _logger.debug(
        "  Pair quality: total=%.3f hard_violations=%d fragment_yield=%d seq=%d",
        pair_score.total, pair_score.hard_violations,
        pair_score.fragment_yield, pair_score.sequenceable_levels,
    )
    if pair_score.hard_violations > 0:
        _logger.debug(
            "  REJECTED: hard_violations=%d for subject %s",
            pair_score.hard_violations, cand.km_degrees,
        )
        return None
    if brief.genre == "invention" and pair_score.sequenceable_levels == 0:
        _logger.debug(
            "  REJECTED: seq=0 unusable for invention, subject %s",
            cand.km_degrees,
        )
        return None
    return (
        cs1_degrees, cs1_pitch_levels, cs1_durations, cs1_transform,
        zone_bounds, catalogue,
    )
