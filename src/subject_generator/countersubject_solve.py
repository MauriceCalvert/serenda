"""CS CP-SAT solve driver (M008 split of countersubject).

``_solve_best_cs_safe`` and its extracted stages -- rhythm preparation, tessitura
sizing, per-candidate solver-context construction, and the per-batch accept/score
loop -- lifted from ``countersubject.py`` as a pure size split (A007). The control
flow, evaluation order, and every solver call are preserved verbatim; the parent
module re-imports the driver back. Selection scoring lives in
``countersubject_scoring`` and the realised gate in ``countersubject_realised_gate``,
which this module imports; those never import back, so the DAG stays acyclic.
"""

import logging
import random
from fractions import Fraction

from common.domain import ResolvedBrief
from theory.harmony import compute_diatonic_bounds, parse_key
from theory.metre import bar_length
from theory.rhythm_enumerate import classify_beats, enumerate_rhythm_patterns, score_rhythmic_complementarity
from theory.sg_constants import (
    CS_FEASIBLE_EARLY_EXIT,
    CS_MAX_DESCENT_DIATONIC,
    CS_MIN_NOTE_DURATION,
    CS_RHYTHM_CANDIDATES_MAX,
    CS_SOLVER_TIME_LIMIT_MS,
    HARPSICHORD_RH_HIGH,
    HARPSICHORD_RH_LOW,
    MAX_CS_FORT_ORDERINGS,
    MIN_CLOSING_DURATION,
    SOLVER_MAX_SPAN_DIATONIC,
)
from subject_generator.solve_pool import solve_batch, solve_workers
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
)
from subject_generator.countersubject_realised_gate import _cs_realised_clean
from subject_generator.countersubject_scoring import _complementary_notes_per_bar, _solution_score

_logger: logging.Logger = logging.getLogger(__name__)

# Effectively unlimited tonic recurrence for the countersubject line: the CS is
# not the subject, so its tonic-repeat cap is opened rather than the subject's tight
# bound. Local to the context builder that seeds MelodicSpec.
_CS_TONIC_MAX_RECURRENCE: int = 99


def _prepare_cs_rhythms(
    brief: ResolvedBrief,
    zone_duration: Fraction,
    zone_onset: Fraction,
    fixed_voices: list[FixedVoice],
    coupled: bool,
) -> list[list[Fraction]] | None:
    """Enumerate, complementarity-sort, cap (uncoupled only) and closing-filter the
    CS rhythm candidates. Return None when no rhythm pattern exists at all."""
    cs_npb: tuple[int, int] = _complementary_notes_per_bar(
        notes_per_bar=brief.notes_per_bar,
    )
    bl: Fraction = bar_length(metre=brief.metre)
    cs_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=zone_duration,
        metre=brief.metre,
        zone_onset=zone_onset,
        zone="fortspinnung",
        notes_per_bar=cs_npb,
        bl=bl,
        min_duration=CS_MIN_NOTE_DURATION,
        max_orderings=MAX_CS_FORT_ORDERINGS,
        filter_duration_runs=False,
    )
    if not cs_rhythms:
        return None
    # Pre-filter by rhythmic complementarity.
    total_enumerated: int = len(cs_rhythms)
    fixed_dur_lists: list[list[Fraction]] = [fv.durations for fv in fixed_voices]
    cs_rhythms.sort(
        key=lambda r: score_rhythmic_complementarity(
            fixed_durations=fixed_dur_lists,
            cs_durations=r,
            zone_onset=zone_onset,
        ),
        reverse=True,
    )
    if not coupled:
        cs_rhythms = cs_rhythms[:CS_RHYTHM_CANDIDATES_MAX]
    # Reject CS rhythms ending shorter than a crotchet.
    cs_rhythms = [r for r in cs_rhythms if r[-1] >= MIN_CLOSING_DURATION]
    _logger.debug(
        "CS rhythms: %d enumerated, %d after complementarity filter",
        total_enumerated,
        len(cs_rhythms),
    )
    return cs_rhythms


def _cs_span_and_tess(
    brief: ResolvedBrief,
    prefix_degrees: list[int] | None,
) -> tuple[int, tuple[int, int] | None]:
    """Compute the CS (max_span_diatonic, tessitura_bounds) from the prefix opening.

    Without a prefix opening the span defaults to SOLVER_MAX_SPAN_DIATONIC and the
    tessitura is unbounded (None); with one, the opening degree/octave seed the
    diatonic bounds and the span is their diatonic width.
    """
    cs_tess: tuple[int, int] | None = None
    cs_span: int = SOLVER_MAX_SPAN_DIATONIC
    if prefix_degrees is not None and len(prefix_degrees) > 0:
        cs_root_pc: int
        cs_mode: str
        cs_root_pc, cs_mode = parse_key(key=brief.home_key)
        cs_tess = compute_diatonic_bounds(
            lo=HARPSICHORD_RH_LOW,
            hi=HARPSICHORD_RH_HIGH,
            root_pc=cs_root_pc,
            mode=brief.mode,
            opening_degree=prefix_degrees[0],
            opening_octave=brief.opening_octave,
        )
        cs_span = cs_tess[1] - cs_tess[0]
    return cs_span, cs_tess


def _solve_context(
    cs_rhythm: list[Fraction],
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    harmonic_slots: list[str],
    zone_onset: Fraction,
    objective_weights: ObjectiveWeights,
    counterpoint_weights: CounterpointWeights,
    max_leap_diatonic: int,
    zone_tag: str,
    suspension_types: frozenset[str],
    prefix_degrees: list[int] | None,
    variable_intervals: frozenset[int],
    stretto_offsets: list[Fraction] | None,
    closing_degrees: frozenset[int] | None,
    cs_span: int,
    cs_tess: tuple[int, int] | None,
) -> SolverContext:
    """Build the SolverContext for one CS rhythm candidate (was the _ctx_for closure)."""
    cs_strong, cs_weak = classify_beats(
        durations=cs_rhythm,
        zone_onset=zone_onset,
        metre=brief.metre,
    )
    # Only use prefix_degrees if the rhythm has enough notes
    effective_prefix: list[int] | None = None
    if prefix_degrees is not None and len(cs_rhythm) >= len(prefix_degrees):
        effective_prefix = prefix_degrees
    return SolverContext(
        melodic=MelodicSpec(
            mode=brief.mode,
            metre=brief.metre,
            harmonic_slots=harmonic_slots,
            inversion_distances=brief.inversion_distances,
            durations=cs_rhythm,
            zone_onset=zone_onset,
            strong_indices=cs_strong,
            weak_indices=cs_weak,
            kopfmotiv_intervals=None,
            zone_tag=zone_tag,
            closing_degrees=closing_degrees,
            tonic_max_recurrence=_CS_TONIC_MAX_RECURRENCE,
            max_leap_diatonic=max_leap_diatonic,
            contour="mixed",
            prefix_degrees=effective_prefix,
        ),
        register=RegisterBounds(
            max_span_diatonic=cs_span,
            max_descent_diatonic=CS_MAX_DESCENT_DIATONIC,
            tessitura_pl_bounds=cs_tess,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=fixed_voices,
            suspension_types=suspension_types,
            variable_intervals=variable_intervals,
            stretto_offsets=stretto_offsets,
        ),
        objective_weights=objective_weights,
        counterpoint_weights=counterpoint_weights,
        time_limit_ms=CS_SOLVER_TIME_LIMIT_MS,
    )


def _process_batch(
    batch: list[list[Fraction]],
    solutions: list[tuple[list[int], list[int]] | None],
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    zone_onset: Fraction,
    coupled: bool,
    best_result: tuple[list[int], list[int], list[Fraction]] | None,
    best_score: int,
    n_feasible: int,
) -> tuple[tuple[list[int], list[int], list[Fraction]] | None, int, int, bool]:
    """Walk one batch's solutions in order, updating the incumbent.

    Returns (best_result, best_score, n_feasible, early_exit). A None solution is
    skipped; a realised-dirty coupled CS is declined; a kept solution is scored and
    may replace the incumbent; the early-exit fires on the kept-count threshold.
    """
    for cs_rhythm, solution in zip(batch, solutions):
        if solution is None:
            continue
        degrees_out, pls_out = solution
        # #0028: the solve no longer vetoes realised parallels (a hard
        # veto over-constrained to infeasibility); decline a
        # realised-dirty CS here instead, against the same check_piece
        # authority the pair gate uses. A declined CS is simply not
        # selected -- clean CS for the same subject remain reachable.
        if coupled and not _cs_realised_clean(
            brief=brief,
            fixed_voices=fixed_voices,
            cs_degrees=degrees_out,
            cs_durations=cs_rhythm,
            cs_pitch_levels=pls_out,
        ):
            continue
        score: int = _solution_score(
            degrees_out=degrees_out,
            pls_out=pls_out,
            cs_rhythm=cs_rhythm,
            fixed_voices=fixed_voices,
            brief=brief,
            zone_onset=zone_onset,
        )
        if score > best_score:
            best_score = score
            best_result = (degrees_out, pls_out, cs_rhythm)
        # Early-exit on KEPT solutions (clean, when coupled; feasible
        # otherwise -- byte-identical to the legacy feasible-count exit).
        n_feasible += 1
        if n_feasible >= CS_FEASIBLE_EARLY_EXIT:
            return best_result, best_score, n_feasible, True
    return best_result, best_score, n_feasible, False


def _solve_best_cs_safe(
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    harmonic_slots: list[str],
    zone_duration: Fraction,
    zone_onset: Fraction,
    objective_weights: ObjectiveWeights,
    counterpoint_weights: CounterpointWeights,
    max_leap_diatonic: int,
    rng: random.Random,
    zone_tag: str = "cs",
    suspension_types: frozenset[str] = frozenset(),
    prefix_degrees: list[int] | None = None,
    variable_intervals: frozenset[int] = frozenset(),
    stretto_offsets: list[Fraction] | None = None,
    closing_degrees: frozenset[int] | None = None,
) -> tuple[list[int], list[int], list[Fraction]] | None:
    """Find the best CS (degrees, pitch_levels, rhythm). Return None if infeasible.

    When prefix_degrees is provided, the first len(prefix_degrees) notes of any
    rhythm pattern that has enough notes will be fixed to those degrees. This allows
    the solver to see the kopfmotiv-body junction and avoid parallels there.
    """
    # #0028: a gesture-led solve (every fixed voice carries an explicit
    # pitch-level contour) enforces D013 at SELECTION time via a realised
    # statement-walk filter (see the loop), early-exiting on the CLEAN count.
    # Drop the candidate cap for that path: a wide gesture head's clean CS
    # often sits on a rhythm past the complementarity-preferred head, and
    # measured end-to-end, searching wider is FASTER overall (a CS that
    # succeeds spares the 30-attempt subject-regeneration retry loop) as well
    # as rendering more gestures. The enumerated path keeps the cap and is
    # byte-identical.
    coupled: bool = bool(fixed_voices) and all(fv.pitch_levels for fv in fixed_voices)
    cs_rhythms: list[list[Fraction]] | None = _prepare_cs_rhythms(
        brief=brief,
        zone_duration=zone_duration,
        zone_onset=zone_onset,
        fixed_voices=fixed_voices,
        coupled=coupled,
    )
    if cs_rhythms is None:
        return None
    # Rule 1: Compute CS tessitura bounds when prefix_degrees gives the opening.
    cs_span: int
    cs_tess: tuple[int, int] | None
    cs_span, cs_tess = _cs_span_and_tess(brief=brief, prefix_degrees=prefix_degrees)
    # The CS candidate solves are independent and dominate compose time. Each
    # solve is num_workers=1 under a DETERMINISTIC-time budget (#0020), so its
    # incumbent is independent of the machine's concurrent load: solving the
    # candidates in parallel is byte-identical to the old sequential loop, only
    # faster. The accept/score/early-exit selection below still walks the
    # candidates in the SAME complementarity-sorted order with the SAME rules,
    # so the chosen CS is unchanged. We solve in batches sized to the pool and
    # stop submitting once the early-exit fires, so the only extra work over the
    # sequential loop is at most one batch of (parallel, free) solves past it.
    best_result: tuple[list[int], list[int], list[Fraction]] | None = None
    best_score: int = -1
    n_feasible: int = 0
    batch_size: int = max(1, min(len(cs_rhythms), solve_workers()))
    for batch_start in range(0, len(cs_rhythms), batch_size):
        batch: list[list[Fraction]] = cs_rhythms[batch_start:batch_start + batch_size]
        ctxs: list[SolverContext] = [
            _solve_context(
                cs_rhythm=r,
                brief=brief,
                fixed_voices=fixed_voices,
                harmonic_slots=harmonic_slots,
                zone_onset=zone_onset,
                objective_weights=objective_weights,
                counterpoint_weights=counterpoint_weights,
                max_leap_diatonic=max_leap_diatonic,
                zone_tag=zone_tag,
                suspension_types=suspension_types,
                prefix_degrees=prefix_degrees,
                variable_intervals=variable_intervals,
                stretto_offsets=stretto_offsets,
                closing_degrees=closing_degrees,
                cs_span=cs_span,
                cs_tess=cs_tess,
            )
            for r in batch
        ]
        solutions: list[tuple[list[int], list[int]] | None] = solve_batch(ctxs)
        best_result, best_score, n_feasible, early_exit = _process_batch(
            batch=batch,
            solutions=solutions,
            brief=brief,
            fixed_voices=fixed_voices,
            zone_onset=zone_onset,
            coupled=coupled,
            best_result=best_result,
            best_score=best_score,
            n_feasible=n_feasible,
        )
        if early_exit:
            break
    return best_result
