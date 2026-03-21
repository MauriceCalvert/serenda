"""CP-SAT constraint solver for pitch sequences."""

import dataclasses
from fractions import Fraction

from ortools.sat.python import cp_model

from src.subject_generator.constants import CHORD_TONES, CONSONANT_INTERVAL_CLASSES
from src.subject_generator.harmony import (
    combined_safe_intervals,
    degree_distance,
    safe_intervals_for_distance,
)
from src.subject_generator.metre import degree_sounding_at
from src.subject_generator.zones import chord_at_onset


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class FixedVoice:
    degrees: list[int]
    durations: list[Fraction]
    onsets: list[Fraction]
    distance: int


@dataclasses.dataclass(frozen=True)
class ObjectiveWeights:
    figure_weight: int
    oscillation_penalty: int
    ascending_bonus: int
    contrary_motion_bonus: int
    oblique_motion_bonus: int
    span_bonus: int = 0
    leap_bonus: int = 0
    suspension_chain_bonus: int = 0
    suspension_individual_bonus: int = 0
    harmonic_direction_bonus: int = 0
    stepwise_bonus: int = 0


@dataclasses.dataclass(frozen=True)
class SolverContext:
    mode: str
    metre: tuple[int, int]
    harmonic_slots: list[str]
    inversion_distances: list[int]
    durations: list[Fraction]
    zone_onset: Fraction
    strong_indices: list[int]
    weak_indices: list[int]
    fixed_voices: list[FixedVoice]
    kopfmotiv_intervals: tuple[int, ...] | None
    zone_tag: str
    closing_degrees: frozenset[int] | None
    tonic_max_recurrence: int
    max_leap_diatonic: int
    contour: str
    ascending_bias: float
    objective_weights: ObjectiveWeights
    time_limit_ms: int
    allow_suspensions: bool = False
    suspension_types: frozenset[str] = dataclasses.field(default_factory=frozenset)
    variable_intervals: frozenset[int] = dataclasses.field(default_factory=frozenset)
    stretto_offsets: list[Fraction] | None = None
    prefix_degrees: list[int] | None = None
    preceding_degree: int | None = None
    max_span_diatonic: int | None = None
    initial_pitch_level: int = 0
    global_pl_bounds: tuple[int, int] | None = None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def solve_pitch_sequence(
    ctx: SolverContext,
) -> list[int] | None:
    """Build and solve a CP-SAT model. Return degree sequence or None if infeasible."""
    n: int = len(ctx.durations)
    assert n > 0, "Empty duration list"

    model: cp_model.CpModel = cp_model.CpModel()

    # Step 1: Variables
    d: list[cp_model.IntVar] = [
        model.new_int_var(lb=1, ub=7, name=f"d_{i}") for i in range(n)
    ]

    # Fix prefix degrees (kopfmotiv positions when CS body is solved together)
    if ctx.prefix_degrees is not None:
        for k in range(min(len(ctx.prefix_degrees), n)):
            model.add(d[k] == ctx.prefix_degrees[k])

    # Pre-compute onsets
    onsets: list[Fraction] = []
    pos: Fraction = ctx.zone_onset
    for dur in ctx.durations:
        onsets.append(pos)
        pos += dur

    # Step 1a: Junction constraint — step away from preceding zone's last
    # degree.  Excludes distance 0 (repetition) so the fort must begin
    # with melodic movement, not a repeated pitch.
    if ctx.preceding_degree is not None:
        allowed_junction: list[int] = [
            a for a in range(1, 8)
            if 0 < abs(degree_distance(d1=ctx.preceding_degree, d2=a)) <= ctx.max_leap_diatonic
        ]
        assert len(allowed_junction) > 0, (
            f"No degrees reachable from preceding_degree={ctx.preceding_degree} "
            f"within max_leap_diatonic={ctx.max_leap_diatonic} (excluding repetition)"
        )
        model.add_allowed_assignments(
            [d[0]], [(a,) for a in allowed_junction],
        )

    # Step 1b: Suspension BoolVar creation + dissonance/resolution constraints
    susp_bools: dict[int, cp_model.IntVar] = {}
    if (
        ctx.allow_suspensions
        and ctx.fixed_voices
        and ctx.zone_tag.startswith("cs_")
    ):
        fv_susp: FixedVoice = ctx.fixed_voices[0]
        for k in ctx.strong_indices:
            if k == 0 or k >= n - 1:
                continue
            is_susp: cp_model.IntVar = model.new_bool_var(name=f"susp_{k}")
            # Preparation: d[k] == d[k-1] (held note)
            model.add(d[k] == d[k - 1]).only_enforce_if(is_susp)
            # Resolution: d[k+1] steps down from d[k]
            res_pairs: list[tuple[int, int]] = [
                (a, b) for a in range(1, 8) for b in range(1, 8)
                if degree_distance(d1=a, d2=b) == -1
            ]
            model.add_allowed_assignments(
                [d[k], d[k + 1]], res_pairs,
            ).only_enforce_if(is_susp)
            # Dissonance requirement: d[k] must form a suspension interval
            # matching one of ctx.suspension_types with the fixed voice.
            # For "7-6": (fv_deg - d[k]) % 7 == 6 (a 7th).
            # For "2-3": (fv_deg - d[k]) % 7 == 1 (a 2nd).
            fv_deg_k: int = degree_sounding_at(
                position=onsets[k],
                onsets=fv_susp.onsets,
                degrees=fv_susp.degrees,
            )
            allowed_susp_intervals: set[int] = set()
            for st in ctx.suspension_types:
                if st == "7-6":
                    allowed_susp_intervals.add(6)
                elif st == "2-3":
                    allowed_susp_intervals.add(1)
            if not allowed_susp_intervals:
                # No explicit types: allow any dissonance
                allowed_susp_intervals = {
                    i for i in range(7) if i not in CONSONANT_INTERVAL_CLASSES
                }
            dissonant_degrees: list[int] = [
                deg for deg in range(1, 8)
                if (fv_deg_k - deg) % 7 in allowed_susp_intervals
            ]
            if not dissonant_degrees:
                model.add(is_susp == 0)
            else:
                model.add_allowed_assignments(
                    [d[k]], [(deg,) for deg in dissonant_degrees],
                ).only_enforce_if(is_susp)
            # Resolution consonance: d[k+1] must be consonant with fixed voice
            fv_deg_k1: int = degree_sounding_at(
                position=onsets[k + 1],
                onsets=fv_susp.onsets,
                degrees=fv_susp.degrees,
            )
            consonant_res_degrees: list[int] = [
                deg for deg in range(1, 8)
                if (fv_deg_k1 - deg) % 7 in CONSONANT_INTERVAL_CLASSES
            ]
            if not consonant_res_degrees:
                model.add(is_susp == 0)
            else:
                model.add_allowed_assignments(
                    [d[k + 1]], [(deg,) for deg in consonant_res_degrees],
                ).only_enforce_if(is_susp)
            susp_bools[k] = is_susp

    # Step 2: Strong-beat chord membership + inversion consonance
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=ctx.inversion_distances,
    )
    for k in ctx.strong_indices:
        onset_k: Fraction = onsets[k]
        chord: str = _chord_at_onset_direct(
            onset=onset_k,
            harmonic_slots=ctx.harmonic_slots,
            metre=ctx.metre,
        )
        ct: frozenset[int] = CHORD_TONES.get(chord, frozenset())
        allowed: list[int] = [
            deg for deg in ct if ((deg - 1) % 7) in safe_set
        ]
        # R014 relaxation: if inversion consonance leaves no degrees,
        # fall back to chord tones alone (inversion is softer than harmony).
        if not allowed:
            allowed = list(ct)
        # Intersect with pairwise consonance from fixed voices
        for fv in ctx.fixed_voices:
            fv_deg: int = degree_sounding_at(
                position=onset_k,
                onsets=fv.onsets,
                degrees=fv.degrees,
            )
            fv_safe: frozenset[int] = safe_intervals_for_distance(
                dist=fv.distance,
            )
            allowed = [
                a for a in allowed
                if (fv_deg - a) % 7 in fv_safe
            ]
        # R6/PR-022: Exclude variable intervals on strong beats unless
        # the position is a suspension (gated by is_susp_k).
        if ctx.variable_intervals and ctx.fixed_voices:
            fv0: FixedVoice = ctx.fixed_voices[0]
            fv0_deg: int = degree_sounding_at(
                position=onset_k,
                onsets=fv0.onsets,
                degrees=fv0.degrees,
            )
            non_variable: list[int] = [
                a for a in allowed
                if (fv0_deg - a) % 7 not in ctx.variable_intervals
            ]
            if non_variable:
                # If this position has a suspension BoolVar, allow variable
                # intervals only when the suspension is active.
                if k in susp_bools:
                    # Variable degrees are allowed only under suspension
                    variable_only: list[int] = [
                        a for a in allowed if a not in non_variable
                    ]
                    if variable_only:
                        model.add_allowed_assignments(
                            [d[k]], [(a,) for a in variable_only],
                        ).only_enforce_if(susp_bools[k])
                allowed = non_variable
        if not allowed:
            return None
        chord_ct = model.add_allowed_assignments(
            [d[k]],
            [(a,) for a in allowed],
        )
        # Bug 1 fix: exempt suspension positions from chord membership
        if k in susp_bools:
            chord_ct.only_enforce_if(susp_bools[k].negated())

    # Step 3: Weak-beat step resolution
    prefix_len: int = len(ctx.prefix_degrees) if ctx.prefix_degrees is not None else 0
    step_pairs: list[tuple[int, int]] = _build_step_pairs(max_dist=2)
    for k in ctx.weak_indices:
        # Skip constraints for positions fully within the prefix (already fixed)
        if k < prefix_len:
            continue
        if k > 0:
            model.add_allowed_assignments([d[k], d[k - 1]], step_pairs)
        if k < n - 1:
            model.add_allowed_assignments([d[k], d[k + 1]], step_pairs)

    # Step 4: Tonic recurrence
    if ctx.zone_tag != "kadenz" and ctx.tonic_max_recurrence < 99:
        tonic_bools: list[cp_model.IntVar] = []
        for k in range(n):
            is_tonic: cp_model.IntVar = model.new_bool_var(name=f"tonic_{k}")
            model.add(d[k] == 1).only_enforce_if(is_tonic)
            model.add(d[k] != 1).only_enforce_if(is_tonic.negated())
            tonic_bools.append(is_tonic)
        model.add(sum(tonic_bools) <= ctx.tonic_max_recurrence)

    # Step 5: Closing degree
    if ctx.closing_degrees is not None:
        model.add_allowed_assignments(
            [d[-1]],
            [(a,) for a in ctx.closing_degrees],
        )

    # Step 6: Max leap
    leap_pairs: list[tuple[int, int]] = _build_step_pairs(
        max_dist=ctx.max_leap_diatonic,
    )
    for k in range(n - 1):
        # Skip leap constraints entirely within the prefix (already fixed)
        if k < prefix_len and k + 1 < prefix_len:
            continue
        model.add_allowed_assignments([d[k], d[k + 1]], leap_pairs)

    # Step 7: Contour
    if ctx.contour == "descending" and n >= 2:
        # Strict non-ascending: each step must be stationary or descending
        # in wrapped degree space. Prevents runaway ascending scales through
        # octave-boundary wrapping (e.g. 5,6,7,1,2,3,4,5 is ascending in
        # pitch despite d[0]==d[-1] in degree space).
        non_asc_pairs: list[tuple[int, int]] = []
        for a in range(1, 8):
            for b in range(1, 8):
                if degree_distance(d1=a, d2=b) <= 0:
                    non_asc_pairs.append((a, b))
        for k in range(n - 1):
            model.add_allowed_assignments([d[k], d[k + 1]], non_asc_pairs)
    elif ctx.contour == "ascending" and n >= 2:
        model.add(d[-1] >= d[0])
    elif ctx.contour == "arch" and n >= 3:
        mid: int = n // 2
        model.add(d[0] <= d[mid])
        model.add(d[mid] >= d[-1])

    # Step 7b: Span constraint (diatonic steps, cumulative pitch tracking)
    if ctx.max_span_diatonic is not None and n >= 2:
        # Precompute degree_distance lookup: dd_table[a][b] = signed step.
        dd_table: dict[tuple[int, int], int] = {
            (a, b): degree_distance(d1=a, d2=b)
            for a in range(1, 8) for b in range(1, 8)
        }
        # pitch_level[k] = cumulative diatonic offset from position 0.
        max_span: int = ctx.max_span_diatonic
        pl: list[cp_model.IntVar] = [
            model.new_int_var(lb=-max_span, ub=max_span, name=f"pl_{k}")
            for k in range(n)
        ]
        # Junction: pl[0] depends on the degree chosen for d[0] and the
        # preceding zone's final degree/pitch-level.
        if ctx.preceding_degree is not None and ctx.initial_pitch_level != 0:
            junction_tuples: list[tuple[int, int]] = []
            for a in range(1, 8):
                dd_val: int = degree_distance(d1=ctx.preceding_degree, d2=a)
                jpl: int = ctx.initial_pitch_level + dd_val
                if -max_span <= jpl <= max_span:
                    junction_tuples.append((a, jpl))
            assert len(junction_tuples) > 0, (
                f"No valid junction pitch levels from preceding_degree="
                f"{ctx.preceding_degree} at initial_pitch_level={ctx.initial_pitch_level}"
            )
            model.add_allowed_assignments([d[0], pl[0]], junction_tuples)
        else:
            model.add(pl[0] == ctx.initial_pitch_level)
        # Precompute the transition table once (same for every step).
        span_tuples: list[tuple[int, int, int, int]] = []
        for a in range(1, 8):
            for b in range(1, 8):
                dd: int = dd_table[(a, b)]
                for lv in range(-max_span, max_span + 1):
                    nlv: int = lv + dd
                    if -max_span <= nlv <= max_span:
                        span_tuples.append((a, b, lv, nlv))
        for k in range(n - 1):
            model.add_allowed_assignments(
                [d[k], d[k + 1], pl[k], pl[k + 1]], span_tuples,
            )
        # Constrain total span: max(pl) - min(pl) <= max_span.
        pl_min: cp_model.IntVar = model.new_int_var(
            lb=-max_span, ub=max_span, name="pl_min",
        )
        pl_max: cp_model.IntVar = model.new_int_var(
            lb=-max_span, ub=max_span, name="pl_max",
        )
        model.add_min_equality(pl_min, pl)
        model.add_max_equality(pl_max, pl)
        model.add(pl_max - pl_min <= max_span)

        # Global bounds: incorporate pitch-level range from prior zones.
        if ctx.global_pl_bounds is not None:
            prior_min, prior_max = ctx.global_pl_bounds
            eff_min: cp_model.IntVar = model.new_int_var(
                lb=-max_span, ub=max_span, name="eff_min",
            )
            eff_max: cp_model.IntVar = model.new_int_var(
                lb=-max_span, ub=max_span, name="eff_max",
            )
            model.add_min_equality(eff_min, [pl_min, model.new_constant(prior_min)])
            model.add_max_equality(eff_max, [pl_max, model.new_constant(prior_max)])
            model.add(eff_max - eff_min <= max_span)

    # Step 8: Pairwise parallel-fifth avoidance (CS only)
    for fv in ctx.fixed_voices:
        prev_strong_k: int | None = None
        for k in ctx.strong_indices:
            if prev_strong_k is None:
                prev_strong_k = k
                continue
            fv_deg_prev: int = degree_sounding_at(
                position=onsets[prev_strong_k],
                onsets=fv.onsets,
                degrees=fv.degrees,
            )
            fv_deg_curr: int = degree_sounding_at(
                position=onsets[k],
                onsets=fv.onsets,
                degrees=fv.degrees,
            )
            forbidden: list[tuple[int, int]] = []
            for a in range(1, 8):
                for b in range(1, 8):
                    int_prev: int = (fv_deg_prev - a) % 7
                    int_curr: int = (fv_deg_curr - b) % 7
                    if int_prev == int_curr and int_prev in (0, 4):
                        dir_fv: int = fv_deg_curr - fv_deg_prev
                        dir_cs: int = b - a
                        if dir_fv != 0 and dir_cs != 0:
                            if (dir_fv > 0) == (dir_cs > 0):
                                forbidden.append((a, b))
            if forbidden:
                model.add_forbidden_assignments(
                    [d[prev_strong_k], d[k]],
                    forbidden,
                )
            prev_strong_k = k

    # Step 8b: Stretto compatibility (R6/PR-043)
    # At each stretto offset, forbid parallel perfect intervals between the
    # CS and the incoming subject entry.
    if ctx.stretto_offsets and ctx.fixed_voices:
        fv_stretto: FixedVoice = ctx.fixed_voices[0]
        for s_offset in ctx.stretto_offsets:
            # Incoming subject starts at s_offset relative to CS start.
            # For each pair of consecutive CS note indices that overlap
            # with the incoming subject, forbid parallel 5ths/8ves.
            prev_k: int | None = None
            prev_incoming_deg: int | None = None
            for k in range(n):
                shifted_pos: Fraction = onsets[k] - s_offset
                if shifted_pos < Fraction(0):
                    continue
                total_fv_dur: Fraction = sum(fv_stretto.durations)
                if shifted_pos >= total_fv_dur:
                    continue
                incoming_deg: int = degree_sounding_at(
                    position=shifted_pos,
                    onsets=fv_stretto.onsets,
                    degrees=fv_stretto.degrees,
                )
                if prev_k is not None and prev_incoming_deg is not None:
                    # Forbid parallel perfect intervals (0=unison, 4=fifth)
                    forbidden_stretto: list[tuple[int, int]] = []
                    for a in range(1, 8):
                        for b in range(1, 8):
                            int_prev_s: int = (prev_incoming_deg - a) % 7
                            int_curr_s: int = (incoming_deg - b) % 7
                            if (
                                int_prev_s == int_curr_s
                                and int_prev_s in (0, 4)
                            ):
                                dir_inc: int = incoming_deg - prev_incoming_deg
                                dir_cs_s: int = b - a
                                if (
                                    dir_inc != 0
                                    and dir_cs_s != 0
                                    and (dir_inc > 0) == (dir_cs_s > 0)
                                ):
                                    forbidden_stretto.append((a, b))
                    if forbidden_stretto:
                        model.add_forbidden_assignments(
                            [d[prev_k], d[k]],
                            forbidden_stretto,
                        )
                prev_k = k
                prev_incoming_deg = incoming_deg

    # Step 9: Objective terms
    objective_terms: list[cp_model.LinearExpr] = []

    # Figure placement
    if ctx.kopfmotiv_intervals is not None and len(ctx.kopfmotiv_intervals) > 0:
        cell_len: int = len(ctx.kopfmotiv_intervals) + 1
        for p in range(n - cell_len + 1):
            # Original intervals
            placed: cp_model.IntVar = model.new_bool_var(name=f"fig_{p}")
            for i in range(len(ctx.kopfmotiv_intervals)):
                interval: int = ctx.kopfmotiv_intervals[i]
                valid_pairs: list[tuple[int, int]] = [
                    (a, b) for a in range(1, 8) for b in range(1, 8)
                    if _wrapped_interval(a, b) == interval
                ]
                if not valid_pairs:
                    model.add(placed == 0)
                    break
                model.add_allowed_assignments(
                    [d[p + i], d[p + i + 1]],
                    valid_pairs,
                ).only_enforce_if(placed)
            objective_terms.append(placed * ctx.objective_weights.figure_weight)

            # Inverted intervals
            placed_inv: cp_model.IntVar = model.new_bool_var(name=f"fig_inv_{p}")
            for i in range(len(ctx.kopfmotiv_intervals)):
                interval_inv: int = -ctx.kopfmotiv_intervals[i]
                valid_pairs_inv: list[tuple[int, int]] = [
                    (a, b) for a in range(1, 8) for b in range(1, 8)
                    if _wrapped_interval(a, b) == interval_inv
                ]
                if not valid_pairs_inv:
                    model.add(placed_inv == 0)
                    break
                model.add_allowed_assignments(
                    [d[p + i], d[p + i + 1]],
                    valid_pairs_inv,
                ).only_enforce_if(placed_inv)
            objective_terms.append(placed_inv * ctx.objective_weights.figure_weight)

    # Oscillation penalty
    for k in range(n - 2):
        osc: cp_model.IntVar = model.new_bool_var(name=f"osc_{k}")
        model.add(d[k] == d[k + 2]).only_enforce_if(osc)
        model.add(d[k] != d[k + 2]).only_enforce_if(osc.negated())
        objective_terms.append(-osc * ctx.objective_weights.oscillation_penalty)

    # Ascending bias
    if ctx.objective_weights.ascending_bonus > 0:
        for k in range(n - 1):
            asc: cp_model.IntVar = model.new_bool_var(name=f"asc_{k}")
            model.add(d[k + 1] > d[k]).only_enforce_if(asc)
            model.add(d[k + 1] <= d[k]).only_enforce_if(asc.negated())
            objective_terms.append(asc * ctx.objective_weights.ascending_bonus)

    # Span bonus: reward d_max - d_min
    if ctx.objective_weights.span_bonus > 0 and n >= 2:
        d_max: cp_model.IntVar = model.new_int_var(
            lb=1, ub=7, name="d_max",
        )
        d_min: cp_model.IntVar = model.new_int_var(
            lb=1, ub=7, name="d_min",
        )
        model.add_max_equality(d_max, d)
        model.add_min_equality(d_min, d)
        objective_terms.append(
            (d_max - d_min) * ctx.objective_weights.span_bonus
        )

    # Leap bonus: reward non-stepwise intervals (abs diff > 1)
    if ctx.objective_weights.leap_bonus > 0 and n >= 2:
        for k in range(n - 1):
            is_leap: cp_model.IntVar = model.new_bool_var(name=f"leap_{k}")
            diff_var: cp_model.IntVar = model.new_int_var(
                lb=-6, ub=6, name=f"diff_{k}",
            )
            abs_diff: cp_model.IntVar = model.new_int_var(
                lb=0, ub=6, name=f"abs_diff_{k}",
            )
            model.add(diff_var == d[k + 1] - d[k])
            model.add_abs_equality(target=abs_diff, expr=diff_var)
            model.add(abs_diff > 1).only_enforce_if(is_leap)
            model.add(abs_diff <= 1).only_enforce_if(is_leap.negated())
            objective_terms.append(is_leap * ctx.objective_weights.leap_bonus)

    # Stepwise bonus: reward |degree_distance(d[k], d[k+1])| == 1
    if ctx.objective_weights.stepwise_bonus > 0 and n >= 2:
        step_set: frozenset[tuple[int, int]] = frozenset(
            (a, b) for a in range(1, 8) for b in range(1, 8)
            if abs(degree_distance(d1=a, d2=b)) == 1
        )
        non_step: list[tuple[int, int]] = [
            (a, b) for a in range(1, 8) for b in range(1, 8)
            if (a, b) not in step_set
        ]
        for k in range(n - 1):
            is_step: cp_model.IntVar = model.new_bool_var(name=f"step_{k}")
            model.add_allowed_assignments(
                [d[k], d[k + 1]], list(step_set),
            ).only_enforce_if(is_step)
            model.add_allowed_assignments(
                [d[k], d[k + 1]], non_step,
            ).only_enforce_if(is_step.negated())
            objective_terms.append(is_step * ctx.objective_weights.stepwise_bonus)

    # Contrary motion (CS only)
    if ctx.fixed_voices and ctx.objective_weights.contrary_motion_bonus > 0:
        fv0: FixedVoice = ctx.fixed_voices[0]
        prev_fv_deg: int | None = None
        prev_strong_idx: int | None = None
        for k in ctx.strong_indices:
            fv_d: int = degree_sounding_at(
                position=onsets[k],
                onsets=fv0.onsets,
                degrees=fv0.degrees,
            )
            if prev_fv_deg is not None and prev_strong_idx is not None:
                fv_dir: int = fv_d - prev_fv_deg
                if fv_dir != 0:
                    contrary: cp_model.IntVar = model.new_bool_var(
                        name=f"contrary_{k}",
                    )
                    if fv_dir > 0:
                        model.add(d[k] < d[prev_strong_idx]).only_enforce_if(contrary)
                        model.add(d[k] >= d[prev_strong_idx]).only_enforce_if(
                            contrary.negated()
                        )
                    else:
                        model.add(d[k] > d[prev_strong_idx]).only_enforce_if(contrary)
                        model.add(d[k] <= d[prev_strong_idx]).only_enforce_if(
                            contrary.negated()
                        )
                    objective_terms.append(
                        contrary * ctx.objective_weights.contrary_motion_bonus
                    )
            prev_fv_deg = fv_d
            prev_strong_idx = k

    # Suspension objectives: individual bonus + chain bonus
    if susp_bools:
        # Individual suspension bonus
        if ctx.objective_weights.suspension_individual_bonus > 0:
            for is_susp_var in susp_bools.values():
                objective_terms.append(
                    is_susp_var * ctx.objective_weights.suspension_individual_bonus
                )
        # Chain bonus: consecutive linked suspensions
        if ctx.objective_weights.suspension_chain_bonus > 0:
            susp_keys: list[int] = sorted(susp_bools.keys())
            for idx in range(len(susp_keys) - 1):
                s1: cp_model.IntVar = susp_bools[susp_keys[idx]]
                s2: cp_model.IntVar = susp_bools[susp_keys[idx + 1]]
                chain: cp_model.IntVar = model.new_bool_var(name=f"chain_{idx}")
                model.add_bool_and([s1, s2]).only_enforce_if(chain)
                model.add_bool_or([s1.negated(), s2.negated()]).only_enforce_if(
                    chain.negated()
                )
                objective_terms.append(
                    chain * ctx.objective_weights.suspension_chain_bonus
                )

    if objective_terms:
        model.maximize(sum(objective_terms))

    # Step 10: Solve
    solver: cp_model.CpSolver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = ctx.time_limit_ms / 1000
    solver.parameters.num_workers = 1  # single thread for determinism
    status: int = solver.solve(model)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return [solver.value(d[i]) for i in range(n)]
    return None


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _build_step_pairs(
    max_dist: int,
) -> list[tuple[int, int]]:
    """Build allowed (a, b) pairs where |degree_distance(a, b)| <= max_dist."""
    pairs: list[tuple[int, int]] = []
    for a in range(1, 8):
        for b in range(1, 8):
            if abs(degree_distance(d1=a, d2=b)) <= max_dist:
                pairs.append((a, b))
    return pairs


def _chord_at_onset_direct(
    onset: Fraction,
    harmonic_slots: list[str],
    metre: tuple[int, int],
) -> str:
    """Look up the chord at onset directly from harmonic_slots."""
    from src.subject_generator.metre import bar_length as _bar_length
    bl: Fraction = _bar_length(metre=metre)
    # Assume 1 slot per bar (simplest case).
    n_slots: int = len(harmonic_slots)
    if n_slots == 0:
        return "I"
    total_dur: Fraction = bl * n_slots
    slot_dur: Fraction = total_dur / n_slots
    idx: int = min(int(onset / slot_dur), n_slots - 1)
    return harmonic_slots[idx]


def _wrapped_interval(
    a: int,
    b: int,
) -> int:
    """Signed diatonic interval from a to b, wrapped to [-3, 3]."""
    return degree_distance(d1=a, d2=b)
