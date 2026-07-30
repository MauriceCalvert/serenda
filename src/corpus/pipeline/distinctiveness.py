"""Cross-composer distinctiveness -- the one genuinely new component (sec.4).

A favourite head is frequent *within* the target composer AND over-represented
*vs* the others. Plain frequency surfaces scales and arpeggios (ubiquitous, not
idiomatic); the signal is the intersection. We score with smoothed log-odds of
per-1k frequencies and rank by own_frequency x max(0, distinctiveness), so a
figure must be both reused and distinctive. The scorer is composer-agnostic:
"own" is whichever composer's table is passed first, "baseline" the pool of the
rest -- so the same pass mines Bach-vs-others, Scarlatti-vs-others, and so on.
"""
import math
from dataclasses import dataclass
from typing import Dict, List

from corpus.pipeline.constants import (
    MIN_BACH_OCCURRENCES,
    MIN_BACH_PIECES,
    SMOOTHING_ALPHA,
)
from corpus.pipeline.mine import MinedFigure
from corpus.pipeline.quality import is_head_candidate


@dataclass
class ScoredFigure:
    figure: MinedFigure
    own_count: int         # occurrences in the target composer
    own_pieces: int        # distinct target-composer pieces
    baseline_count: int    # occurrences in the pooled others
    freq_own: float        # per 1000 windows, target composer
    freq_baseline: float   # per 1000 windows, pooled others
    distinctiveness: float
    rank: float


def score(
    own_table: Dict[str, MinedFigure],
    own_total: int,
    baseline_table: Dict[str, MinedFigure],
    baseline_total: int,
    alpha: float = SMOOTHING_ALPHA,
    min_occurrences: int = MIN_BACH_OCCURRENCES,
    min_pieces: int = MIN_BACH_PIECES,
) -> List[ScoredFigure]:
    """Rank the target composer's head signatures by reuse x distinctiveness.

    `own_table` is the target composer; `baseline_table` the pool of the rest.
    Only figures that clear the "favourite" gate (recur, across several pieces)
    are scored. The gate thresholds are injectable so a small test corpus can
    relax them.
    """
    assert own_total > 0, "own_total must be > 0 -- nothing was mined"
    assert baseline_total > 0, "baseline_total must be > 0 -- baseline empty"
    assert alpha > 0, "smoothing alpha must be > 0"
    assert min_occurrences >= 1 and min_pieces >= 1, "gate thresholds must be >= 1"
    scored: List[ScoredFigure] = []
    for signature, figure in own_table.items():
        if not is_head_candidate(figure.intervals):
            continue
        own_count = figure.count
        if own_count < min_occurrences:
            continue
        if figure.num_pieces < min_pieces:
            continue
        freq_own = own_count / own_total * 1000.0
        baseline_figure = baseline_table.get(signature)
        baseline_count = baseline_figure.count if baseline_figure else 0
        freq_baseline = baseline_count / baseline_total * 1000.0
        distinctiveness = math.log((freq_own + alpha) / (freq_baseline + alpha))
        rank = own_count * max(0.0, distinctiveness)
        scored.append(ScoredFigure(
            figure=figure,
            own_count=own_count,
            own_pieces=figure.num_pieces,
            baseline_count=baseline_count,
            freq_own=freq_own,
            freq_baseline=freq_baseline,
            distinctiveness=distinctiveness,
            rank=rank,
        ))
    scored.sort(key=lambda s: s.rank, reverse=True)
    return scored
