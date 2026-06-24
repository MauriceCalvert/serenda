"""Phase 4: Countersubject generation via CP-SAT with transformed kopfmotiv prefix."""

import logging
import os
import random
import threading
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction

from common.domain import ResolvedBrief, SubjectZones
from subject_generator.sg_constants import (
    CONTRARY_MOTION_BONUS,
    CS_FEASIBLE_EARLY_EXIT,
    CS_MAX_DESCENT_DIATONIC,
    CS_MIN_NOTE_DURATION,
    CS_RHYTHM_CANDIDATES_MAX,
    CS_SOLVER_TIME_LIMIT_MS,
    HARPSICHORD_RH_HIGH,
    HARPSICHORD_RH_LOW,
    LEAP_BONUS,
    MAJOR_SEMITONES,
    STEPWISE_BONUS,
    MAX_CS_FORT_ORDERINGS,
    MIN_CLOSING_DURATION,
    MINOR_SEMITONES,
    SOLVER_MAX_SPAN_DIATONIC,
)
from subject_generator.harmony import (
    compute_diatonic_bounds,
    compute_variable_intervals,
    consonant_cs_degrees,
    parse_key,
)
from subject_generator.metre import (
    bar_length,
    degree_sounding_at,
    strong_beat_onsets_in_range,
)
from subject_generator.rhythm_enum import (
    classify_beats,
    enumerate_rhythm_patterns,
    score_rhythmic_complementarity,
)
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
    solve_pitch_sequence,
)
from subject_generator.transform import (
    TransformResult,
    generate_cs_kopfmotiv_candidates,
)

__all__ = ["double_counterpoint_dud_beats", "generate_countersubject"]


_logger: logging.Logger = logging.getLogger(__name__)

# CS rhythm candidates are solved in parallel (see _solve_best_cs_safe). Each
# solve is independent and bounded by CP-SAT DETERMINISTIC time (#0020), so its
# incumbent does not depend on how many sibling solves share the machine --
# concurrency is byte-identical, only faster. Default to one worker per core; a
# multi-seed batch (compose_cli's ProcessPool) sets SERENDA_CS_SOLVE_WORKERS
# lower so the per-process pools do not oversubscribe the shared cores.
_CS_SOLVE_WORKERS: int = max(
    1, int(os.environ.get("SERENDA_CS_SOLVE_WORKERS", os.cpu_count() or 1))
)

# A single process-wide pool shared by ALL countersubject solves, across every
# concurrent pair attempt. One bounded pool means overlapping attempts funnel
# their CS solves through the SAME cores, instead of each attempt spawning its
# own _CS_SOLVE_WORKERS-thread pool and oversubscribing the machine. That lets
# generate() run attempts concurrently (overlapping the serial subject solves)
# while the CS solves still collectively use the cores at most once over. Lazily
# built; never explicitly shut down (concurrent.futures' atexit joins it at
# interpreter exit). Determinism is unaffected -- each solve is num_workers=1
# under a deterministic-time budget (#0020), independent of the pool.
_cs_pool: ThreadPoolExecutor | None = None
_cs_pool_lock: threading.Lock = threading.Lock()


def _shared_cs_pool() -> ThreadPoolExecutor:
    global _cs_pool
    if _cs_pool is None:
        with _cs_pool_lock:
            if _cs_pool is None:
                _cs_pool = ThreadPoolExecutor(
                    max_workers=_CS_SOLVE_WORKERS, thread_name_prefix="cs_solve",
                )
    return _cs_pool

_CS_WEIGHTS_CACHE: dict[str, int] | None = None


def _load_cs_weights() -> dict[str, int]:
    """Expressive CS weights from data/rules/cs_weights.yaml
    (wire-but-zeroed, #0003): defaults to zeros when absent so the v8
    output stays byte-identical until the operator moves a weight."""
    global _CS_WEIGHTS_CACHE
    if _CS_WEIGHTS_CACHE is not None:
        return _CS_WEIGHTS_CACHE
    import yaml
    from common.constants import _ROOT
    path = _ROOT / "data" / "rules" / "cs_weights.yaml"
    weights: dict[str, int] = {
        "suspension_chain_bonus": 0,
        "suspension_individual_bonus": 0,
        "strong_beat_dissonance_penalty": 0,
    }
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            data: dict = yaml.safe_load(fh)
        for key in weights:
            if key in data:
                weights[key] = int(data[key])
    _CS_WEIGHTS_CACHE = weights
    return weights


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def double_counterpoint_dud_beats(
    fixed_voices: list[FixedVoice],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
    span: Fraction,
) -> list[tuple[Fraction, list[int]]]:
    """Metric strong-beat onsets in [0, span) where NO CS degree is
    consonant with all *fixed_voices* simultaneously (#0056).

    Such a beat forces a clang no CS rhythm or pitch can dodge, so the
    (subject, answer, ...) set is a DUD for double counterpoint. Returns
    (onset, [fv_degree per voice]) per dud beat; an empty list means a
    clean double-counterpoint CS is feasible at every strong beat. Cheap:
    degree-class set arithmetic over metric strong beats, no CP-SAT -- so
    the whole candidate pool can be screened before the expensive CS
    solve."""
    duds: list[tuple[Fraction, list[int]]] = []
    for onset in strong_beat_onsets_in_range(
        start=Fraction(0), end=span, metre=metre,
    ):
        fixed: list[tuple[int, int, bool]] = []
        fv_degs: list[int] = []
        for fv in fixed_voices:
            deg: int = degree_sounding_at(
                position=onset, onsets=fv.onsets, degrees=fv.degrees,
            )
            fixed.append((deg, fv.distance, fv.consonance_only))
            fv_degs.append(deg)
        allowed: frozenset[int] = consonant_cs_degrees(
            fixed=fixed, inversion_distances=inversion_distances, mode=mode,
        )
        if not allowed:
            duds.append((onset, fv_degs))
    return duds


def generate_countersubject(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    km_degrees: tuple[int, ...],
    km_durations: tuple[Fraction, ...],
    fixed_voices: list[FixedVoice],
    harmonic_slots: list[str],
    objective_weights: ObjectiveWeights,
    max_leap_diatonic: int,
    rng: random.Random,
    zones: SubjectZones,
    stretto_offset: Fraction,
) -> tuple[list[int], list[int], list[Fraction], str] | None:
    """Generate CS via full CP-SAT solve with transformed kopfmotiv as prefix.

    Step 1: derive CS kopfmotiv degrees from subject kopfmotiv via inversion.
    Step 2: solve entire CS duration with prefix_degrees fixed to the
            transformed kopfmotiv (solver sees the full picture).

    Returns (degrees, pitch_levels, durations, transform_name) or None.
    """
    expressive: dict[str, int] = _load_cs_weights()
    cs_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=objective_weights.figure_weight,
        ascending_bonus=objective_weights.ascending_bonus,
        stepwise_bonus=STEPWISE_BONUS,
        leap_bonus=LEAP_BONUS,
        # #0027 Move 4: the CS line span also feeds the (demoted) hard
        # reject, so the CS solve carries the same relaxable texture cost.
        line_span_excess_penalty=objective_weights.line_span_excess_penalty,
        line_span_soft_target=objective_weights.line_span_soft_target,
    )
    # The four counterpoint-only weights (Wave 4a-1 split): contrary motion is
    # the subject solve's constant (CONTRARY_MOTION_BONUS, the value the subject
    # path always carried), the suspension bonuses and the #0036 strong-beat
    # dissonance price come wire-but-zeroed from cs_weights.yaml.
    cs_cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=CONTRARY_MOTION_BONUS,
        strong_beat_dissonance_penalty=expressive["strong_beat_dissonance_penalty"],
        suspension_individual_bonus=expressive["suspension_individual_bonus"],
        suspension_chain_bonus=expressive["suspension_chain_bonus"],
    )
    susp_types: frozenset[str] = frozenset()

    # Step 1: CS kopfmotiv via transformation
    cs_km_candidates: list[TransformResult] = generate_cs_kopfmotiv_candidates(
        subject_kopfmotiv_degrees=km_degrees,
        subject_kopfmotiv_durations=km_durations,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        brief=brief,
        harmonic_slots=harmonic_slots,
        zone_onset=Fraction(0),
        metre=brief.metre,
    )
    cs_transform: str = "cp_sat"
    prefix: list[int] | None = None
    if cs_km_candidates:
        best_km: TransformResult = cs_km_candidates[0]
        prefix = list(best_km.degrees)
        cs_transform = best_km.transform_name

    # R6: variable intervals and stretto offsets
    var_intervals: frozenset[int] = compute_variable_intervals(
        distances=brief.inversion_distances,
    )
    stretto_offs: list[Fraction] | None = None
    if brief.stretto != "none":
        stretto_offs = [stretto_offset]

    # Step 2: full CP-SAT solve with prefix
    result: tuple[list[int], list[Fraction]] | None = _solve_best_cs_safe(
        brief=brief,
        fixed_voices=fixed_voices,
        harmonic_slots=harmonic_slots,
        zone_duration=sum(subject_durations),
        zone_onset=Fraction(0),
        objective_weights=cs_weights,
        counterpoint_weights=cs_cp_weights,
        max_leap_diatonic=max_leap_diatonic,
        rng=rng,
        zone_tag="cs",
        suspension_types=susp_types,
        prefix_degrees=prefix,
        variable_intervals=var_intervals,
        stretto_offsets=stretto_offs,
    )
    if result is None:
        return None
    return (result[0], result[1], result[2], cs_transform)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


def _complementary_notes_per_bar(
    notes_per_bar: tuple[int, int],
) -> tuple[int, int]:
    """Return a shifted note-count range for rhythmic contrast in CS voices."""
    return (max(1, notes_per_bar[0] - 1), max(2, notes_per_bar[1] - 1))


def _count_harsh_contacts(
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    cs_onset: Fraction,
    fixed_voices: list[FixedVoice],
    mode: str,
) -> int:
    """Count Case B harsh contacts: sustained CS note vs passing fv attacks.

    A harsh contact is a fv attack during a sustained CS note (>= crotchet)
    that forms a diatonic 7th (class 6) or tritone with the CS degree.
    """
    scale_st: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES

    # Build CS onset/end arrays.
    cs_onsets: list[Fraction] = []
    pos: Fraction = cs_onset
    for dur in cs_durations:
        cs_onsets.append(pos)
        pos += dur
    cs_ends: list[Fraction] = [onset + dur for onset, dur in zip(cs_onsets, cs_durations)]

    count: int = 0
    for fv in fixed_voices:
        if not fv.consonance_only:
            continue
        for fi, fv_onset in enumerate(fv.onsets):
            if fv_onset < cs_onsets[0] or fv_onset >= cs_ends[-1]:
                continue
            # Find which CS note is sounding.
            for k in range(len(cs_degrees)):
                if cs_onsets[k] <= fv_onset < cs_ends[k]:
                    if cs_onsets[k] == fv_onset:
                        break  # simultaneous attack, not a sustain clash
                    if cs_durations[k] < Fraction(1, 4):
                        break  # short note, not exposed
                    cs_d: int = cs_degrees[k]
                    fv_d: int = fv.degrees[fi]
                    diatonic_iv: int = (fv_d - cs_d) % 7
                    if diatonic_iv == 6:
                        count += 1
                    elif diatonic_iv in (3, 4):
                        if (scale_st[fv_d] - scale_st[cs_d]) % 12 == 6:
                            count += 1
                    break
    return count


def _cs_realised_clean(
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    cs_pitch_levels: list[int],
) -> bool:
    """True iff the solved CS, realised in the canonical statement alignment,
    is one the pair gate would accept.

    The realised-pitch authority (#0028): the subject (fixed_voices[0]) vs CS
    pairing is judged by the SAME function the gate uses
    (generate.statement_pair_faults) -- D013 parallels and unprepared
    dissonances in every gate-key mode PLUS the home-key crossed minor 2nd --
    at the gate's own anchor (subject oct 5, CS oct 4). Sharing the one
    authority is what keeps the gate predicate and the predicate the CS solver
    optimises toward from drifting: an earlier copy here both omitted the
    crossing kind and realised the CS an extra octave lower (oct 5 - n_fixed),
    where crossing -- octave-sensitive, unlike parallels -- can never appear,
    so a gesture head's crossing CS looked clean here and was then dropped by
    the gate, losing the gesture.

    Applied at SELECTION time, never as a solver veto -- a declined CS removes
    nothing from the feasible set, so the clean CS for the same subject stay
    reachable (unlike the reverted hard Step 8c, which over-constrained to
    infeasibility).

    The remaining fixed voices (the answer, in double counterpoint, #0056) are
    checked PAIRWISE for parallels/dissonances only -- the gate judges solely
    subject-vs-cs1, so the crossing is not applied there, and parallels are
    octave-invariant so the answer anchor is immaterial. Pairwise (not one
    combined 3-voice texture) avoids a spurious subject-vs-answer clash that no
    candidate CS could clear, which would drop the whole subject."""
    from checker.piece_checker import check_piece
    from subject_generator.generate import _pair_gate_keys, statement_pair_faults
    from subject_generator.harmony import realise_statement_voices
    # Subject (fixed_voices[0]) vs cs: the EXACT pair-gate predicate via the
    # single authority -- parallels/dissonances in every journey-mode key AND
    # the home-key crossed minor 2nd, realised at the gate's own anchor
    # (subject oct 5, cs oct 4). Sharing the authority is what keeps the gate
    # and this selection check from drifting (#0028): the pre-fix copy here
    # both omitted the crossing kind AND realised at a wider anchor (cs oct
    # 5 - n_fixed) where crossing -- octave-sensitive, unlike parallels -- can
    # never appear, so a gesture's crossing CS looked clean here and was then
    # dropped by the gate.
    subject = fixed_voices[0]
    if statement_pair_faults(
        subject_degrees=subject.degrees,
        subject_durations=subject.durations,
        subject_pitch_levels=subject.pitch_levels,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        cs_pitch_levels=cs_pitch_levels,
        brief=brief,
        metre=brief.metre,
    ):
        return False
    # Remaining fixed voices (the answer, in double counterpoint, #0056): the
    # cs must also be parallel/dissonance-clean against them, since it
    # accompanies the answer when the pair inverts. The gate does NOT judge
    # these pairings, so only parallels/dissonances apply (octave-invariant --
    # the anchor here is immaterial), never the crossing.
    for i, fv in enumerate(fixed_voices[1:], start=1):
        for key in _pair_gate_keys(brief=brief):
            notes = realise_statement_voices(
                voices=[
                    (list(fv.degrees), list(fv.durations), list(fv.pitch_levels), 5 - i),
                    (list(cs_degrees), list(cs_durations), list(cs_pitch_levels),
                     5 - len(fixed_voices)),
                ],
                key=key, metre=brief.metre,
            )
            if any(
                f.kind in ("parallel_perfect", "unprepared_dissonance")
                for f in check_piece(notes=notes, metre=brief.metre)
            ):
                return False
    return True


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
    # Rule 1: Compute CS tessitura bounds when prefix_degrees gives the opening.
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
    # The CS candidate solves are independent and dominate compose time. Each
    # solve is num_workers=1 under a DETERMINISTIC-time budget (#0020), so its
    # incumbent is independent of the machine's concurrent load: solving the
    # candidates in parallel is byte-identical to the old sequential loop, only
    # faster. The accept/score/early-exit selection below still walks the
    # candidates in the SAME complementarity-sorted order with the SAME rules,
    # so the chosen CS is unchanged. We solve in batches sized to the pool and
    # stop submitting once the early-exit fires, so the only extra work over the
    # sequential loop is at most one batch of (parallel, free) solves past it.
    def _ctx_for(cs_rhythm: list[Fraction]) -> SolverContext:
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
                tonic_max_recurrence=99,  # effectively unlimited for countersubject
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

    best_result: tuple[list[int], list[int], list[Fraction]] | None = None
    best_score: int = -1
    n_feasible: int = 0
    pool: ThreadPoolExecutor = _shared_cs_pool()
    batch_size: int = max(1, min(len(cs_rhythms), _CS_SOLVE_WORKERS))
    for batch_start in range(0, len(cs_rhythms), batch_size):
        batch: list[list[Fraction]] = cs_rhythms[batch_start:batch_start + batch_size]
        ctxs: list[SolverContext] = [_ctx_for(r) for r in batch]
        solutions: list[tuple[list[int], list[int]] | None] = list(
            pool.map(lambda c: solve_pitch_sequence(ctx=c), ctxs)
        )
        early_exit: bool = False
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
            variety: int = sum(
                1 for a, b in zip(degrees_out, degrees_out[1:]) if a != b
            )
            harsh_penalty: int = _count_harsh_contacts(
                cs_degrees=degrees_out,
                cs_durations=cs_rhythm,
                cs_onset=zone_onset,
                fixed_voices=fixed_voices,
                mode=brief.mode,
            )
            score: int = variety * 10 - harsh_penalty * 15
            if score > best_score:
                best_score = score
                best_result = (degrees_out, pls_out, cs_rhythm)
            # Early-exit on KEPT solutions (clean, when coupled; feasible
            # otherwise -- byte-identical to the legacy feasible-count exit).
            n_feasible += 1
            if n_feasible >= CS_FEASIBLE_EARLY_EXIT:
                early_exit = True
                break
        if early_exit:
            break
    return best_result
