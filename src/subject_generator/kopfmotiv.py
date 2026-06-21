"""Exhaustive Kopfmotiv search for the subject generator pipeline."""

import itertools
import logging
import random
from fractions import Fraction

from subject_generator.answer_generator import generate_answer
from common.domain import IntervalPoint, ResolvedBrief, VoiceEvent
from subject_generator.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)
from subject_generator.gestures import mode_congruence
from subject_generator.sg_constants import (
    CHORD_TONES,
    GESTURE_MODE_CONGRUENCE_WEIGHT,
    KM_LEAP_FLOOR_DIATONIC,
    KM_MIN_CHARACTERISTIC_LEAPS,
    KM_TONIC_MAX_COUNT,
    KOPFMOTIV_EXHAUST_LIMIT,
    KOPFMOTIV_MIN_POOL,
    KOPFMOTIV_QUALITY_THRESHOLD,
    KOPFMOTIV_SPAN_FUGUE,
    KOPFMOTIV_SPAN_INV,
)
from subject_generator.harmony import (
    combined_safe_intervals,
    semitones,
)
from subject_generator.objective import (
    KopfmotivCandidate,
    rank_candidates,
    score_kopfmotiv,
)
from subject_generator.rhythm_enum import classify_beats
from subject_generator.zones import chord_at_onset


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def search_kopfmotiv(
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rhythm_patterns: list[list[Fraction]],
    rng: random.Random,
    gesture_seeds: list | None = None,
    gesture_bias: float = 0.0,
) -> list[KopfmotivCandidate]:
    """Return top-K Kopfmotiv candidates ranked by transform utility.

    Enumerates signed interval tuples (not degree tuples) so that
    pitch direction is unambiguous.  Degrees and pitch levels are
    derived from the intervals.

    Two admission paths feed one ranked pool (#0027, affect-owned gesture
    admission):

    * ENUMERATED candidates run the full machine-pool gate stack:
      _passes_legality_filters (opening degree, affect max-leap) and
      _passes_interest_filters (no_repeat, tonic cap, characteristic leap
      -- memorability heuristics tuned for the enumerator) plus the
      e/f/g checks in _evaluate_candidate (chord membership, inversion
      consonance, stretto). The interest heuristics run HERE and only
      here.

    * CURATED gestures (gesture_seeds) are admitted UNCONDITIONALLY
      (steer-not-dictate, composer_gesture_steering.md 2.1: the #0027
      affect allow-list is removed). The interest heuristics never judge
      a seed (a gesture repeats notes or runs stepwise on purpose), and
      its head leaps are licensed by the gesture itself, not the affect's
      max_leap_semitones (that cap governs only the generated continuation
      / CS). What still constrains a seed is HARD: the e/f/g legality
      checks in _evaluate_candidate (chord membership, inversion
      consonance, stretto) here, and the D013/R015 statement walk
      downstream -- correctness, not taste. Character is shaped by the
      soft gesture_bias (and the affect/mode congruence steer), never a
      hard gate.

    gesture_seeds (Phase S S1, v1_5 OD-A route c): concrete
    (interval-tuple, rhythm) instantiations of the head-gesture
    vocabulary (gestures.gesture_seeds). Admitted seeds get gesture_bias
    added to their score and carry the gesture name. None/0.0 (the
    wire-but-zeroed default) leaves the v8 enumeration byte-identical.
    """
    assert len(rhythm_patterns) > 0, "No rhythm patterns for Kopfmotiv zone"

    note_counts: set[int] = {len(p) for p in rhythm_patterns}
    span_limit: int = (
        KOPFMOTIV_SPAN_FUGUE
        if brief.stretto == "required"
        else KOPFMOTIV_SPAN_INV
    )

    # Build valid interval set: [-max_leap, -1] ∪ [+1, +max_leap]
    max_leap: int = KM_LEAP_FLOOR_DIATONIC + 1  # allow up to a fifth
    valid_intervals: list[int] = (
        list(range(-max_leap, 0)) + list(range(1, max_leap + 1))
    )

    all_candidates: list[KopfmotivCandidate] = []

    for n_notes in sorted(note_counts):
        patterns_for_n: list[list[Fraction]] = [
            p for p in rhythm_patterns if len(p) == n_notes
        ]
        n_intervals: int = n_notes - 1

        for interval_seq in itertools.product(valid_intervals, repeat=n_intervals):
            # Derive degrees from intervals.
            degrees: list[int] = [brief.opening_degree]
            for iv in interval_seq:
                degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
            deg_tuple: tuple[int, ...] = tuple(degrees)

            # Derive pitch levels (cumulative sum of intervals).
            pls: list[int] = [0]
            for iv in interval_seq:
                pls.append(pls[-1] + iv)
            pl_tuple: tuple[int, ...] = tuple(pls)

            if not _passes_legality_filters(degrees=deg_tuple, brief=brief):
                continue
            # The interest heuristics run on enumerated candidates only.
            if not _passes_interest_filters(
                degrees=deg_tuple,
                pitch_levels=pl_tuple,
            ):
                continue
            for pat in patterns_for_n:
                candidate: KopfmotivCandidate | None = _evaluate_candidate(
                    degrees=deg_tuple,
                    pitch_levels=pl_tuple,
                    brief=brief,
                    harmonic_slots=harmonic_slots,
                    pattern=pat,
                    span_limit=span_limit,
                )
                if candidate is not None:
                    all_candidates.append(candidate)

    # Curated gestures join the pool unconditionally (the #0027 affect
    # allow-list is removed). The interest gates and the affect head
    # max-leap never run on them; only _evaluate_candidate's e/f/g legality
    # (chord membership, inversion consonance, stretto -- hard correctness)
    # can still drop a seed here, and the D013/R015 statement walk does so
    # downstream. Selection is shaped SOFTLY by gesture_bias plus the
    # affect/mode congruence steer (2.3), not a hard gate.
    # name -> affect/mode congruence in [0,1], for the positional steer below.
    congruence_by_name: dict[str, float] = {}
    if gesture_seeds:
        import dataclasses as _dc

        admitted: dict[str, int] = {}
        for seed in gesture_seeds:
            degrees = [brief.opening_degree]
            for iv in seed.intervals:
                degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
            pls = [0]
            for iv in seed.intervals:
                pls.append(pls[-1] + iv)
            candidate = _evaluate_candidate(
                degrees=tuple(degrees),
                pitch_levels=tuple(pls),
                brief=brief,
                harmonic_slots=harmonic_slots,
                pattern=list(seed.durations),
                span_limit=span_limit,
            )
            if candidate is None:
                continue
            all_candidates.append(_dc.replace(
                candidate,
                score=candidate.score + gesture_bias,
                gesture=seed.name,
            ))
            congruence_by_name[seed.name] = mode_congruence(
                brief.mode, seed.minor_affinity,
            )
            admitted[seed.name] = admitted.get(seed.name, 0) + 1
        _logger.debug(
            "gesture seeds admitted (post e/f/g legality): %s",
            sorted(admitted.items()),
        )

    genre_type: str = (
        "fugue"
        if brief.stretto in ("required", "expected")
        else "invention"
    )
    ranked: list[KopfmotivCandidate] = rank_candidates(
        candidates=all_candidates,
        genre_type=genre_type,
    )

    # Score distribution diagnostic — how many candidates cluster near the top?
    if ranked:
        best: float = ranked[0].score
        unique_degs: set[tuple[int, ...]] = set()
        for c in ranked:
            unique_degs.add(c.degrees)
        thresholds: list[float] = [1.0, 0.95, 0.90, 0.85, 0.80]
        counts: list[int] = []
        deg_counts: list[int] = []
        for t in thresholds:
            floor: float = best * t
            pool: list[KopfmotivCandidate] = [c for c in ranked if c.score >= floor]
            pool_degs: set[tuple[int, ...]] = {c.degrees for c in pool}
            counts.append(len(pool))
            deg_counts.append(len(pool_degs))
        _logger.debug(
            "km score distribution: total=%d unique_heads=%d best=%.4f",
            len(ranked), len(unique_degs), best,
        )
        _logger.debug(
            "  ≥100%%=%d(%dh) ≥95%%=%d(%dh) ≥90%%=%d(%dh) ≥85%%=%d(%dh) ≥80%%=%d(%dh)",
            counts[0], deg_counts[0],
            counts[1], deg_counts[1],
            counts[2], deg_counts[2],
            counts[3], deg_counts[3],
            counts[4], deg_counts[4],
        )

    # Per-rhythm-best selection: take the top candidate for each
    # distinct rhythm pattern.  This prevents transform-utility scores
    # from always picking the same rhythm across seeds.  Each curated
    # template gets one representative; the seed RNG picks among them.
    if ranked:
        best_per_rhythm: dict[tuple[Fraction, ...], KopfmotivCandidate] = {}
        for c in ranked:
            if c.durations not in best_per_rhythm:
                best_per_rhythm[c.durations] = c
        rhythm_pool: list[KopfmotivCandidate] = list(best_per_rhythm.values())

        # Backfill: if we have fewer rhythm representatives than
        # MIN_POOL, add more candidates from the ranked list (different
        # degree sequences for already-represented rhythms).
        if len(rhythm_pool) < KOPFMOTIV_MIN_POOL:
            seen: set[tuple[int, ...]] = {c.degrees for c in rhythm_pool}
            for c in ranked:
                if c.degrees not in seen:
                    rhythm_pool.append(c)
                    seen.add(c.degrees)
                if len(rhythm_pool) >= KOPFMOTIV_MIN_POOL:
                    break

        rng.shuffle(rhythm_pool)

        # Phase S S1: the pool the continuation consumes is shuffled
        # (per-seed variety), so the score bonus alone cannot bias
        # SELECTION — it only secures a gesture's per-rhythm slot
        # against same-rhythm v8 candidates. The ranking bias proper
        # is positional: each gesture-born candidate's shuffled slot
        # is scaled by (1 - bias), so at 1.0 gestures lead the pool
        # in their shuffled relative order and at small values they
        # barely move. Deterministic; never runs at bias 0.
        #
        # 2.3 affect/mode congruence steer rides THIS channel (not the
        # score, which the shuffle erases for selection): a gesture whose
        # mined habitat matches the piece's mode is pulled further to the
        # front by congruence * weight. At the zeroed weight (default) the
        # pull is 0 and the order is byte-identical.
        if gesture_seeds and gesture_bias > 0:
            fraction: float = min(gesture_bias, 1.0)
            keyed: list[tuple[float, int, int, KopfmotivCandidate]] = [
                (
                    (i * (1.0 - fraction)
                     - congruence_by_name.get(c.gesture, 0.0)
                     * GESTURE_MODE_CONGRUENCE_WEIGHT)
                    if c.gesture is not None else float(i),
                    0 if c.gesture is not None else 1,  # gestures win ties
                    i,
                    c,
                )
                for i, c in enumerate(rhythm_pool)
            ]
            rhythm_pool = [
                c for _pos, _g, _i, c in sorted(
                    keyed, key=lambda t: (t[0], t[1], t[2]),
                )
            ]
        return rhythm_pool

    return []


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _passes_legality_filters(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
) -> bool:
    """Legality group (always applied to every candidate).

    Structural / physical gates that no candidate may waive:
      - opening degree from the brief
      - max-leap ceiling (instrument physical limit)

    The remaining legality gates -- strong-beat chord membership (e),
    inversion consonance (f), stretto compatibility (g), answer
    derivation -- live in _evaluate_candidate and likewise apply to every
    candidate. Taste preferences (span, direction change, closing chord
    tone) are scored by _score_melodic_quality, not gated here.
    """
    if degrees[0] != brief.opening_degree:
        return False
    if not _check_max_leap(degrees=degrees, brief=brief):
        return False
    return True


def _passes_interest_filters(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
) -> bool:
    """Interest group: memorability heuristics for the ENUMERATED pool.

    Three gates keyed by symbolic name (L002): no_repeat (no consecutive
    repeated degrees), tonic_cap (tonic must not dominate the kopfmotiv),
    characteristic_leap (at least one distinctive realised leap). These
    are tuned for machine-enumerated candidates, where a repeated note or
    an all-stepwise opening usually signals a dull candidate. They run on
    enumerated candidates only (#0027): a curated gesture is pre-judged
    interesting by curation, so the affect allow-list -- not these
    heuristics -- decides whether it is admitted.
    """
    for i in range(len(degrees) - 1):
        if degrees[i] == degrees[i + 1]:
            return False
    tonic_count: int = sum(1 for d in degrees if d == 1)
    if tonic_count > KM_TONIC_MAX_COUNT:
        return False
    if not _has_characteristic_leap(pitch_levels=pitch_levels):
        return False
    return True


def _check_contour(
    degrees: tuple[int, ...],
    contour: str,
) -> bool:
    """Return True if the degree sequence matches the required contour."""
    if contour == "mixed":
        return True
    n: int = len(degrees)
    if n < 2:
        return True

    if contour == "arch":
        for p in range(1, n - 1):
            ok: bool = True
            for i in range(p):
                if degrees[i + 1] < degrees[i]:
                    ok = False
                    break
            if not ok:
                continue
            for i in range(p, n - 1):
                if degrees[i + 1] > degrees[i]:
                    ok = False
                    break
            if ok:
                return True
        return False

    if contour == "descending":
        if degrees[0] > degrees[-1]:
            return True
        if degrees[0] == degrees[-1]:
            return any(d > degrees[0] for d in degrees[1:-1])
        return False

    if contour == "ascending":
        if degrees[-1] > degrees[0]:
            return True
        if degrees[0] == degrees[-1]:
            return any(d < degrees[0] for d in degrees[1:-1])
        return False

    assert False, f"Unknown contour {contour!r}"


def _check_direction_change(
    degrees: tuple[int, ...],
) -> bool:
    """Return True if the sequence has at least one direction reversal."""
    signs: list[int] = []
    for i in range(1, len(degrees)):
        diff: int = degrees[i] - degrees[i - 1]
        if diff > 0:
            signs.append(1)
        elif diff < 0:
            signs.append(-1)
    if not signs:
        return False
    first_nonzero: int | None = None
    for s in signs:
        if s != 0:
            if first_nonzero is None:
                first_nonzero = s
            elif s != first_nonzero:
                return True
    return False


def _check_max_leap(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
) -> bool:
    """Return True if no interval exceeds the instrument's max leap."""
    n: int = len(degrees)
    if n < 2:
        return True

    ceiling: int = brief.interval_vocabulary.max_leap_semitones

    for i in range(n - 1):
        st_a: int = semitones(degree=degrees[i], mode=brief.mode)
        st_b: int = semitones(degree=degrees[i + 1], mode=brief.mode)
        if abs(st_b - st_a) > ceiling:
            return False

    return True


def _has_characteristic_leap(
    pitch_levels: tuple[int, ...],
) -> bool:
    """Return True if at least one realised interval is a leap.

    Pitch levels are the canonical representation — no wrapping.
    """
    count: int = 0

    for i in range(len(pitch_levels) - 1):
        if abs(pitch_levels[i + 1] - pitch_levels[i]) >= KM_LEAP_FLOOR_DIATONIC:
            count += 1

    return count >= KM_MIN_CHARACTERISTIC_LEAPS


def _check_stretto_at_offset(
    degrees: tuple[int, ...],
    durations: list[Fraction],
    answer_degrees: tuple[int, ...],
    answer_durations: list[Fraction],
    offset: Fraction,
) -> bool:
    """Return True if subject-vs-subject AND subject-vs-answer are clean at offset."""
    # Subject vs subject
    ev_lead: list[VoiceEvent] = build_voice_events(
        degrees=list(degrees),
        durations=durations,
        onset_offset=Fraction(0),
        key="C",
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    ev_follow: list[VoiceEvent] = build_voice_events(
        degrees=list(degrees),
        durations=durations,
        onset_offset=offset,
        key="C",
        reference_reg=CHECKER_CS_REGISTER,
    )
    common: list[Fraction] = find_common_offsets(
        events_a=ev_lead,
        events_b=ev_follow,
    )
    if common:
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=ev_lead,
            events_b=ev_follow,
            common_offsets=common,
        )
        if detect_parallel_faults(
            points=points,
            treatment="stretto",
            key="C",
            stretto_offset=offset,
        ):
            return False

    # Subject vs answer
    ev_ans: list[VoiceEvent] = build_voice_events(
        degrees=list(answer_degrees),
        durations=answer_durations,
        onset_offset=offset,
        key="C",
        reference_reg=CHECKER_CS_REGISTER,
    )
    common_ans: list[Fraction] = find_common_offsets(
        events_a=ev_lead,
        events_b=ev_ans,
    )
    if common_ans:
        points_ans: list[IntervalPoint] = compute_interval_sequence(
            events_a=ev_lead,
            events_b=ev_ans,
            common_offsets=common_ans,
        )
        if detect_parallel_faults(
            points=points_ans,
            treatment="stretto",
            key="C",
            stretto_offset=offset,
        ):
            return False

    return True


def _evaluate_candidate(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    pattern: list[Fraction],
    span_limit: int,
) -> KopfmotivCandidate | None:
    """Apply rhythm-dependent legality gates; if passed, score and return.

    The degree-only gates (legality: opening, max leap; interest: no_repeat,
    tonic cap, characteristic leap) must already be checked by
    _passes_legality_filters / _passes_interest_filters. The (e)/(f)/(g)
    gates below are legality and apply to every candidate.
    """
    # (e) Strong-beat chord membership
    strong_indices, _ = classify_beats(
        durations=pattern,
        zone_onset=Fraction(0),
        metre=brief.metre,
    )
    for k in strong_indices:
        onset: Fraction = sum(pattern[:k], Fraction(0))
        active_chord: str = chord_at_onset(
            onset=onset,
            harmonic_slots=harmonic_slots,
            brief=brief,
        )
        if degrees[k] not in CHORD_TONES[active_chord]:
            return None

    # (f) Inversion consonance
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    for k in strong_indices:
        if ((degrees[k] - 1) % 7) not in safe_set:
            return None

    # (g) Stretto compatibility
    answer_degs, answer_durs = generate_answer(
        subject_degrees=list(degrees),
        subject_durations=pattern,
        answer_type="tonal",
        opening_degree=brief.opening_degree,
        subject_modulates=False,
        answer_key_path=None,
        home_key=brief.home_key,
    )
    if brief.stretto != "none":
        if not _check_stretto_at_offset(
            degrees=degrees,
            durations=pattern,
            answer_degrees=tuple(answer_degs),
            answer_durations=answer_durs,
            offset=sum(pattern, Fraction(0)),
        ):
            return None

    # Score
    return score_kopfmotiv(
        degrees=degrees,
        pitch_levels=pitch_levels,
        brief=brief,
        harmonic_slots=harmonic_slots,
        durations=pattern,
        answer_degrees=tuple(answer_degs),
        answer_durations=answer_durs,
        span_limit=span_limit,
    )
