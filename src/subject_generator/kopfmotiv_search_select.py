"""Post-rank stages of search_kopfmotiv: diagnostics, selection and steers (M008).

_log_score_distribution is the pure post-rank diagnostic; _select_rhythm_pool picks
one representative per distinct rhythm, backfills to MIN_POOL, shuffles (the sole
RNG draw of the search), then applies the gesture-congruence and pinned-archetype
positional steers. The steers are pure reorderings pulled verbatim from the original
search body. The facade orchestrator passes the mode-congruence weight in as a value
so its monkeypatch still governs selection.
"""

import logging
import random
from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_archetype import _archetype_match_ratio
from theory.sg_constants import (
    KM_ARCHETYPE_STEER_WEIGHT,
    KOPFMOTIV_MIN_POOL,
)


_logger: logging.Logger = logging.getLogger(__name__)


def _log_score_distribution(
    *,
    ranked: list[KopfmotivCandidate],
) -> None:
    """Debug-log how many candidates cluster near the top score. Pure diagnostic."""
    if not ranked:
        return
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
        "  >=100%%=%d(%dh) >=95%%=%d(%dh) >=90%%=%d(%dh) >=85%%=%d(%dh) >=80%%=%d(%dh)",
        counts[0], deg_counts[0],
        counts[1], deg_counts[1],
        counts[2], deg_counts[2],
        counts[3], deg_counts[3],
        counts[4], deg_counts[4],
    )


def _apply_gesture_steer(
    *,
    rhythm_pool: list[KopfmotivCandidate],
    gesture_seeds: list | None,
    gesture_bias: float,
    mode_congruence_weight: float,
    congruence_by_name: dict[str, float],
) -> list[KopfmotivCandidate]:
    """Positionally pull gesture-born candidates forward (congruence steer).

    Rides the shuffled index, not the score (the shuffle erased it). Returns
    the pool unchanged unless seeds are present at positive bias."""
    if not (gesture_seeds and gesture_bias > 0):
        return rhythm_pool
    fraction: float = min(gesture_bias, 1.0)
    keyed: list[tuple[float, int, int, KopfmotivCandidate]] = [
        (
            (i * (1.0 - fraction)
             - congruence_by_name.get(c.gesture, 0.0)
             * mode_congruence_weight)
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


def _apply_archetype_steer(
    *,
    rhythm_pool: list[KopfmotivCandidate],
    brief: ResolvedBrief,
) -> list[KopfmotivCandidate]:
    """Positionally pull pinned-archetype matches to the front of the pool.

    Returns the pool unchanged when no archetype is pinned."""
    if not brief.archetype_pinned:
        return rhythm_pool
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


def _select_rhythm_pool(
    *,
    ranked: list[KopfmotivCandidate],
    brief: ResolvedBrief,
    rng: random.Random,
    gesture_seeds: list | None,
    gesture_bias: float,
    mode_congruence_weight: float,
    congruence_by_name: dict[str, float],
) -> list[KopfmotivCandidate]:
    """One representative per rhythm, shuffled, then the two positional steers.

    Returns [] for an empty ranked pool (the original else-branch)."""
    if not ranked:
        return []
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
    rhythm_pool = _apply_gesture_steer(
        rhythm_pool=rhythm_pool,
        gesture_seeds=gesture_seeds,
        gesture_bias=gesture_bias,
        mode_congruence_weight=mode_congruence_weight,
        congruence_by_name=congruence_by_name,
    )
    rhythm_pool = _apply_archetype_steer(rhythm_pool=rhythm_pool, brief=brief)
    return rhythm_pool
