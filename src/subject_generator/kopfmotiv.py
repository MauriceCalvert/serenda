"""Exhaustive Kopfmotiv search for the subject generator pipeline.

This module is the public facade for the Kopfmotiv search. The search body is
decomposed across sibling modules for M008 (kopfmotiv_filters, kopfmotiv_evaluate,
kopfmotiv_sequence, kopfmotiv_archetype, kopfmotiv_search_pool,
kopfmotiv_search_select); their public helpers are re-imported below so external
callers resolve the historical import paths unchanged. search_kopfmotiv itself is
a thin orchestrator that wires the stages in their original order.
"""

import logging
import random
from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_archetype import _archetype_match_ratio
from subject_generator.kopfmotiv_search_pool import (
    _admit_gesture_seeds,
    _admit_sequence_seeds,
    _enumerate_candidates,
)
from subject_generator.kopfmotiv_search_select import (
    _log_score_distribution,
    _select_rhythm_pool,
)
from subject_generator.kopfmotiv_sequence import _has_transposed_cell_repeat
from subject_generator.objective import rank_candidates
from theory.sg_constants import (
    GESTURE_MODE_CONGRUENCE_WEIGHT,
    KM_LEAP_FLOOR_DIATONIC,
    KOPFMOTIV_SPAN_FUGUE,
    KOPFMOTIV_SPAN_INV,
)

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
    keep_all: bool = False,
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

    keep_all: return the FULL ranked pool instead of the top-K rhythm-pool
    selection -- the exhaustive-sweep entry (subject_dcp_search) that must
    not discard heads. Default False keeps every existing caller
    byte-identical (no rng draw is skipped before the selection stage, so
    the burned-seed sequence up to here is unchanged either way).
    """
    assert len(rhythm_patterns) > 0, "No rhythm patterns for Kopfmotiv zone"

    note_counts: set[int] = {len(p) for p in rhythm_patterns}
    span_limit: int = (
        KOPFMOTIV_SPAN_FUGUE
        if brief.stretto == "required"
        else KOPFMOTIV_SPAN_INV
    )

    # Build valid interval set: [-max_leap, -1] U [+1, +max_leap]
    max_leap: int = KM_LEAP_FLOOR_DIATONIC + 1  # allow up to a fifth
    valid_intervals: list[int] = (
        list(range(-max_leap, 0)) + list(range(1, max_leap + 1))
    )

    # Stage 1: the diatonic enumeration is the floor of the pool.
    all_candidates: list[KopfmotivCandidate] = _enumerate_candidates(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=rhythm_patterns,
        valid_intervals=valid_intervals,
        note_counts=note_counts,
        span_limit=span_limit,
    )

    # Stage 2: curated gestures join the pool unconditionally (#0027). The
    # congruence map feeds the positional steer during selection.
    gesture_candidates, congruence_by_name = _admit_gesture_seeds(
        gesture_seeds=gesture_seeds,
        brief=brief,
        harmonic_slots=harmonic_slots,
        span_limit=span_limit,
        gesture_bias=gesture_bias,
    )
    all_candidates.extend(gesture_candidates)

    # Stage 3: a pinned `sequence` archetype contributes constructed heads
    # (#0101); the unpinned corpus is untouched.
    all_candidates.extend(_admit_sequence_seeds(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=rhythm_patterns,
        span_limit=span_limit,
    ))

    genre_type: str = (
        "fugue"
        if brief.stretto in ("required", "expected")
        else "invention"
    )
    ranked: list[KopfmotivCandidate] = rank_candidates(
        candidates=all_candidates,
        genre_type=genre_type,
    )

    _log_score_distribution(ranked=ranked)

    if keep_all:
        return ranked

    # GESTURE_MODE_CONGRUENCE_WEIGHT is read HERE, from this module's globals,
    # so the test-suite monkeypatch of the facade attribute governs selection;
    # it flows into the selection stage as a plain value.
    return _select_rhythm_pool(
        ranked=ranked,
        brief=brief,
        rng=rng,
        gesture_seeds=gesture_seeds,
        gesture_bias=gesture_bias,
        mode_congruence_weight=GESTURE_MODE_CONGRUENCE_WEIGHT,
        congruence_by_name=congruence_by_name,
    )
