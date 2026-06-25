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
from subject_generator.gestures import load_head_gestures, mode_congruence
from subject_generator.sg_constants import (
    CHORD_TONES,
    GESTURE_MODE_CONGRUENCE_WEIGHT,
    KM_ARCHETYPE_STEER_WEIGHT,
    KM_ARCHETYPE_STEP_INTERVAL,
    KM_ARCHETYPE_THIRD_INTERVAL,
    KM_LEAP_FLOOR_DIATONIC,
    KM_MIN_CHARACTERISTIC_LEAPS,
    KM_SEQUENCE_CELL_INTERVALS,
    KM_SEQUENCE_CELL_NOTES,
    KM_SEQUENCE_STEPWISE_FACTOR,
    KM_SEQUENCE_TRANSPOSE_INTERVALS,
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
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.objective import (
    rank_candidates,
    score_kopfmotiv,
)
from subject_generator.rhythm_enum import classify_beats
from subject_generator.zones import chord_at_onset

__all__ = ["search_kopfmotiv"]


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

    # Sequence head constructor (#0101): a pinned `sequence` archetype is a
    # repeated-cell-at-transposition shape the diatonic enumerator never builds
    # (it enumerates free interval tuples, not restated cells). Construct the
    # sequence heads here and run them through the SAME e/f/g legality gates
    # (_evaluate_candidate) every other candidate faces, so an illegal sequence
    # head simply falls out and the brute pool remains the floor. Fires only on
    # the pin, so the unpinned corpus is untouched (A005).
    if brief.archetype_pinned and brief.archetype == "sequence":
        for seq in _sequence_seeds(brief=brief, rhythm_patterns=rhythm_patterns):
            degrees = [brief.opening_degree]
            for iv in seq:
                degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
            pls = [0]
            for iv in seq:
                pls.append(pls[-1] + iv)
            for pat in rhythm_patterns:
                if len(pat) != len(pls):
                    continue
                seq_candidate: KopfmotivCandidate | None = _evaluate_candidate(
                    degrees=tuple(degrees),
                    pitch_levels=tuple(pls),
                    brief=brief,
                    harmonic_slots=harmonic_slots,
                    pattern=pat,
                    span_limit=span_limit,
                )
                if seq_candidate is not None:
                    all_candidates.append(seq_candidate)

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
    #
    # Archetype steer, part 1 (#0101): when a family is PINNED, each rhythm's
    # representative is the highest family-MATCHING candidate for that rhythm
    # (rank breaks ties), not merely the top-ranked one. Without this the family
    # head would be collapsed away here -- a chromatic gesture or a constructed
    # sequence cell that is not top-ranked for its rhythm would never reach the
    # positional reorder below. Unpinned, the selection is the historical
    # top-ranked-per-rhythm, so the corpus is byte-identical (A005).
    if ranked:
        best_per_rhythm: dict[tuple[Fraction, ...], KopfmotivCandidate] = {}
        if brief.archetype_pinned:
            best_match: dict[tuple[Fraction, ...], float] = {}
            for c in ranked:
                m: float = _archetype_match_ratio(
                    candidate=c, archetype=brief.archetype,
                )
                prior: float | None = best_match.get(c.durations)
                if prior is None or m > prior:
                    best_match[c.durations] = m
                    best_per_rhythm[c.durations] = c
        else:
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

        # Archetype steer (#0101): an EXPLICITLY pinned family pulls matching
        # heads to the FRONT of the (already shuffled) pool. This rides the
        # positional channel exactly like the gesture-congruence steer above —
        # the shuffle erased the score, so a score bonus could not bias
        # selection; reordering can. A candidate's pull is its family-match
        # ratio in [0,1] (the fraction of adjacent intervals that fingerprint
        # the family) times KM_ARCHETYPE_STEER_WEIGHT, subtracted from its
        # shuffled index so a fully-matching head sorts ahead of an unmatched
        # one. Deterministic and stable; fires ONLY on a pin, so the unpinned
        # corpus is byte-identical (A005).
        if brief.archetype_pinned:
            archetype_keyed: list[tuple[float, int, KopfmotivCandidate]] = [
                (
                    float(i) - _archetype_match_ratio(
                        candidate=c, archetype=brief.archetype,
                    ) * KM_ARCHETYPE_STEER_WEIGHT,
                    i,
                    c,
                )
                for i, c in enumerate(rhythm_pool)
            ]
            rhythm_pool = [
                c for _pull, _i, c in sorted(
                    archetype_keyed, key=lambda t: (t[0], t[1]),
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


def _sequence_seeds(
    brief: ResolvedBrief,
    rhythm_patterns: list[list[Fraction]],
) -> list[tuple[int, ...]]:
    """Signed interval tuples for the pinned `sequence` archetype (#0101).

    A real-sequence head is a short cell restated at a fixed diatonic
    transposition: `cell`, then `cell + t`, then `cell + 2t`, ... so the SAME
    shape recurs a step/third higher (or lower) each time. The cell has
    KM_SEQUENCE_CELL_NOTES notes whose internal interval is `internal`; the
    restatement transposes by `transpose`. We enumerate every (internal,
    transpose) pair from the constant vocabularies with internal != transpose
    (the asymmetry that makes the repeat audible rather than a bland scale,
    D006), restated to fill each distinct note-count the rhythm enumeration
    offers. Returning a SPREAD of shapes lets the e/f/g legality gates
    downstream keep the ones that land chord tones on strong beats -- a single
    fixed shape would usually be rejected from a degree-1 opening, leaving the
    family unhonourable.

    Deterministic (the vocabularies are ordered). Returns interval tuples only;
    _evaluate_candidate derives degrees/levels and applies the gates, so an
    illegal restatement falls out of the pool, the brute floor remaining."""
    cell_len: int = KM_SEQUENCE_CELL_NOTES
    note_counts: set[int] = {len(p) for p in rhythm_patterns}
    seeds: list[tuple[int, ...]] = []
    seen: set[tuple[int, ...]] = set()
    for n_notes in sorted(note_counts):
        if n_notes < 2 * cell_len:
            continue
        repeats: int = n_notes // cell_len
        for transpose in KM_SEQUENCE_TRANSPOSE_INTERVALS:
            for internal in KM_SEQUENCE_CELL_INTERVALS:
                if internal == transpose:
                    continue  # a scale, not a restatement (D006 asymmetry)
                levels: list[int] = []
                for r in range(repeats):
                    base: int = r * transpose
                    for j in range(cell_len):
                        levels.append(base + j * internal)
                # Tail notes (n_notes not a clean cell multiple) continue the
                # last cell so the rhythm is fully covered.
                while len(levels) < n_notes:
                    levels.append(levels[-1] + internal)
                intervals: tuple[int, ...] = tuple(
                    levels[i + 1] - levels[i] for i in range(n_notes - 1)
                )
                if intervals in seen:
                    continue
                seen.add(intervals)
                seeds.append(intervals)
    return seeds


def _archetype_match_ratio(
    candidate: KopfmotivCandidate,
    archetype: str,
) -> float:
    """Return a candidate's match to a PINNED archetype family in [0, 1].

    The positional steer (#0101) reads this: 1.0 = a textbook member of the
    family, 0.0 = no family character, pulled to the back. Each family has its
    own fingerprint, read off the candidate's signed diatonic pitch levels:

    * scalar  -- fraction of adjacent intervals that are steps (|d| == 1): runs.
    * triadic -- fraction that are thirds (|d| == 2): broken-chord skips.
    * compound -- fraction that are leaps (|d| >= floor) AND reverse the sign of
      the previous interval: the alternating wide leaps that imply two voices in
      one line.
    * chromatic -- the diatonic enumerator emits no semitones, so an enumerated
      head can never carry chromatic colour; only the gesture-pool path can
      (gestures.py). A candidate matches iff it was seeded by a chromatic head
      gesture (carries an `archetype == "chromatic"` gesture name).
    * sequence -- the diatonic enumerator never builds a repeated-cell head;
      only the sequence constructor does. A candidate matches iff it carries a
      detectable transposed-cell repeat in its pitch levels.

    The two non-diatonic families (chromatic / sequence) return 0.0 for an
    enumerated candidate, so the steer leaves the constructed/gesture-born heads
    leading and the brute heads behind.
    """
    pls: tuple[int, ...] = candidate.pitch_levels
    diffs: list[int] = [pls[i + 1] - pls[i] for i in range(len(pls) - 1)]
    if not diffs:
        return 0.0

    if archetype == "scalar":
        steps: int = sum(1 for d in diffs if abs(d) == KM_ARCHETYPE_STEP_INTERVAL)
        return steps / len(diffs)

    if archetype == "triadic":
        thirds: int = sum(
            1 for d in diffs if abs(d) == KM_ARCHETYPE_THIRD_INTERVAL
        )
        return thirds / len(diffs)

    if archetype == "compound":
        alternating_leaps: int = 0
        for i, d in enumerate(diffs):
            if abs(d) < KM_LEAP_FLOOR_DIATONIC:
                continue
            if i == 0:
                alternating_leaps += 1
                continue
            if d * diffs[i - 1] < 0:  # sign reversal -> implied second voice
                alternating_leaps += 1
        return alternating_leaps / len(diffs)

    if archetype == "chromatic":
        return _is_chromatic_gesture(gesture=candidate.gesture)

    assert archetype == "sequence", (
        f"unexpected pinned archetype {archetype!r}; expected one of "
        f"scalar/triadic/compound/chromatic/sequence"
    )
    return _sequence_coverage(pitch_levels=pls)


def _is_chromatic_gesture(gesture: str | None) -> float:
    """1.0 iff *gesture* names a chromatic head gesture, else 0.0.

    The chromatic archetype lives only in the gesture vocabulary (the diatonic
    enumerator emits no semitones); a head matches the pinned chromatic family
    exactly when it was seeded by a gesture the YAML tags `archetype:
    chromatic`. Reads the loaded table so the membership stays data-driven."""
    if gesture is None:
        return 0.0
    table: dict[str, dict] = load_head_gestures()
    entry: dict | None = table.get(gesture)
    if entry is None:
        return 0.0
    return 1.0 if entry.get("archetype") == "chromatic" else 0.0


def _has_transposed_cell_repeat(pitch_levels: tuple[int, ...]) -> bool:
    """True iff the head contains a cell RESTATED at a fixed transposition.

    A real sequence head is `cell` then `cell + k` for some non-zero diatonic
    k: the SAME interval shape recurring a step/third up or down. Detect it by
    taking the first cell and the next cell-length window and checking the
    second is the first shifted by a single constant offset.

    A plain scale is a degenerate case (cell [0,1] "restated" up a third gives
    [2,3]), so the bare offset test is not enough: the head must read as a
    RESTART, not a continued run. We require the boundary jump (cell's last note
    to the restatement's first note) to DIFFER from the cell's own internal
    interval -- the asymmetry that makes a sequence audible as repetition rather
    than a scale (D006). The constructor builds exactly this asymmetric shape;
    an enumerated scale does not, which is why the pinned-sequence fixture can
    tell them apart."""
    return _sequence_coverage(pitch_levels=pitch_levels) > 0.0


def _sequence_coverage(pitch_levels: tuple[int, ...]) -> float:
    """How strongly the head reads as a real sequence, in [0, 1].

    Walks consecutive cell-length windows from the front and counts how many
    form a consistent transposed chain: each window must equal the FIRST cell
    shifted by a constant multiple of one transposition step, and the chain's
    boundary jump must differ from the cell's internal interval (the D006
    asymmetry that distinguishes a restatement from a continued scale). The
    coverage is the fraction of the head's notes inside that chain, so a genuine
    multi-restatement sequence scores higher than a 4-note incidental coincidence
    -- letting the constructed sequence heads outrank a stepwise figure that only
    accidentally restates a two-note cell. 0.0 = no restatement at all."""
    n: int = len(pitch_levels)
    cell_len: int = KM_SEQUENCE_CELL_NOTES
    if n < 2 * cell_len or cell_len < 2:
        return 0.0
    first: tuple[int, ...] = pitch_levels[:cell_len]
    internal: int = first[1] - first[0]
    second_start: int = pitch_levels[cell_len]
    step: int = second_start - first[0]
    if step == 0:
        return 0.0
    boundary: int = second_start - first[cell_len - 1]
    if boundary == internal:
        return 0.0  # a continued scale, not a restatement
    # Count consecutive cells that continue the transposed chain.
    cells_in_chain: int = 1
    while (cells_in_chain + 1) * cell_len <= n:
        base: int = pitch_levels[cells_in_chain * cell_len]
        expected_base: int = first[0] + cells_in_chain * step
        if base != expected_base:
            break
        if not all(
            pitch_levels[cells_in_chain * cell_len + j] - first[j]
            == cells_in_chain * step
            for j in range(cell_len)
        ):
            break
        cells_in_chain += 1
    coverage: float = (cells_in_chain * cell_len) / n
    # Distinctiveness tie-break: a sequence whose cell OR transposition involves
    # a skip/leap (not a plain step) reads MORE audibly as a sequence than a
    # stepwise neighbour figure that only incidentally restates a two-note cell.
    # Scale the coverage by this so the constructed (leapier) sequence outranks
    # the step coincidence -- separating the pinned-sequence head from the
    # pinned-scalar head. Bounded in (0, 1]; a pure-step sequence keeps the
    # floor factor, a leapy one reaches 1.0.
    distinctive: bool = abs(internal) >= KM_ARCHETYPE_THIRD_INTERVAL or (
        abs(step) >= KM_ARCHETYPE_THIRD_INTERVAL
    )
    return coverage * (1.0 if distinctive else KM_SEQUENCE_STEPWISE_FACTOR)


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
