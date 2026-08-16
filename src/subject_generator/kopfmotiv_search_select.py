"""Post-search stages of search_kopfmotiv: the score-distribution diagnostic and the
GATE-and-PICK selection (subject_gate_and_pick.md).

_log_score_distribution is a pure diagnostic. _select_rhythm_pool is the selection: it dedupes the
admissible candidates, ranks them by pair-viability, caps the pool, and shuffles -- a uniform draw
among the feasible. The former positional steers (gesture-bias, pinned-archetype) were RETIRED with
the argmax they rode: gate-and-pick does not steer, and the +0.5 gesture steer was a prime
clustering cause.
"""

import logging
import random
from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_archetype import _archetype_match_ratio
from theory.sg_constants import (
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


def _select_rhythm_pool(
    *,
    ranked: list[KopfmotivCandidate],
    brief: ResolvedBrief,
    rng: random.Random,
    gesture_seeds: list | None,
    gesture_bias: float,
) -> list[KopfmotivCandidate]:
    """GATE-and-PICK (subject_gate_and_pick.md): select for FEASIBILITY, cap, THEN uniform-shuffle
    -- replacing the old best-per-rhythm + score-backfill + gesture/archetype steers.

    Every candidate reaching here already passed the admissibility gates in _evaluate_candidate
    (rejected ones are None-filtered upstream). Selection is no longer a ranking to a single
    favourite -- but it is not a blind uniform draw either. The subject search is EXPENSIVE and the
    continuation is tried lazily until the first head yields a valid subject+CS, so WHICH heads sit
    in the bounded pool decides both speed and success. Two failure modes bracket it (measured
    2026-08-16, and days of prior tuning): a uniform sample of 20 misses every feasible subject for
    a hard seed (the tail rhythm gate removed the minim-bearing ones the old ranking happened to
    surface first), so it fails; the FULL admissible set makes a hard seed exhaust hundreds of heads
    and time out.

    So: rank the admissible by head PAIR-VIABILITY (clean invertibility, then clean stretto), keep
    the top KOPFMOTIV_MIN_POOL, and shuffle THAT. The cap keeps the search bounded; the feasibility
    sort makes the kept pool the heads most likely to yield a valid subject; the shuffle makes the
    winner a uniform draw among those feasible heads -- variety without the argmax's single
    favourite (operator 2026-08-16: "choose 20 selecting for feasible, then try").

    A PINNED archetype narrows the admissible set to that family (a gate, not a steer). `gesture_seeds`
    / `gesture_bias` are RETIRED -- the +0.5 gesture steer was a prime clustering cause -- and kept
    only for signature compatibility until the knob diet removes them.

    Returns [] for an empty pool (the caller asserts, naming the emptying gate)."""
    del gesture_seeds, gesture_bias  # retired: gate-and-pick does not steer
    if not ranked:
        return []
    pool: list[KopfmotivCandidate] = ranked
    if brief.archetype_pinned:
        matched: list[KopfmotivCandidate] = [
            c for c in ranked
            if _archetype_match_ratio(candidate=c, archetype=brief.archetype) > 0.0
        ]
        # A pinned family that admits nothing draws over the whole set rather than emptying.
        pool = matched or ranked
    seen: set[tuple[tuple[int, ...], tuple[Fraction, ...]]] = set()
    admissible: list[KopfmotivCandidate] = []
    for c in pool:
        key: tuple[tuple[int, ...], tuple[Fraction, ...]] = (c.degrees, c.durations)
        if key not in seen:
            seen.add(key)
            admissible.append(c)
    # Select the most PAIR-VIABLE heads (invertible, then strettable) -- the feasibility signals
    # score_kopfmotiv already computed -- then cap; the shuffle below draws uniformly among them.
    admissible.sort(
        key=lambda c: (c.n_clean_inversion_keys, c.n_clean_stretto_offsets),
        reverse=True,
    )
    feasible: list[KopfmotivCandidate] = admissible[:KOPFMOTIV_MIN_POOL]
    rng.shuffle(feasible)
    return feasible
