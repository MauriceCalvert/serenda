"""Cross-composer distinctiveness -- the one genuinely new component (sec.4).

A favourite head is frequent *within* Bach AND over-represented *vs* other
composers. Plain frequency surfaces scales and arpeggios (ubiquitous, not
Bachian); the signal is the intersection. We score with smoothed log-odds of
per-1k frequencies and rank by frequency_in_Bach x max(0, distinctiveness),
so a figure must be both reused and distinctive.
"""
import math
from dataclasses import dataclass
from typing import Dict, List

from pipeline.constants import (
    MIN_BACH_OCCURRENCES,
    MIN_BACH_PIECES,
    SMOOTHING_ALPHA,
)
from pipeline.mine import MinedFigure
from pipeline.quality import is_head_candidate


@dataclass
class ScoredFigure:
    figure: MinedFigure
    bach_count: int
    bach_pieces: int
    baseline_count: int
    freq_bach: float       # per 1000 windows
    freq_baseline: float   # per 1000 windows
    distinctiveness: float
    rank: float


def score(
    bach_table: Dict[str, MinedFigure],
    bach_total: int,
    baseline_table: Dict[str, MinedFigure],
    baseline_total: int,
    alpha: float = SMOOTHING_ALPHA,
    min_occurrences: int = MIN_BACH_OCCURRENCES,
    min_pieces: int = MIN_BACH_PIECES,
) -> List[ScoredFigure]:
    """Rank Bach head signatures by reuse x distinctiveness (best first).

    Only figures that clear the "favourite" gate (recur, across several
    pieces) are scored. The gate thresholds are injectable so a small test
    corpus can relax them.
    """
    assert bach_total > 0, "bach_total must be > 0 -- nothing was mined"
    assert baseline_total > 0, "baseline_total must be > 0 -- baseline empty"
    assert alpha > 0, "smoothing alpha must be > 0"
    assert min_occurrences >= 1 and min_pieces >= 1, "gate thresholds must be >= 1"
    scored: List[ScoredFigure] = []
    for signature, figure in bach_table.items():
        if not is_head_candidate(figure.intervals):
            continue
        bach_count = figure.count
        if bach_count < min_occurrences:
            continue
        if figure.num_pieces < min_pieces:
            continue
        freq_bach = bach_count / bach_total * 1000.0
        baseline_figure = baseline_table.get(signature)
        baseline_count = baseline_figure.count if baseline_figure else 0
        freq_baseline = baseline_count / baseline_total * 1000.0
        distinctiveness = math.log((freq_bach + alpha) / (freq_baseline + alpha))
        rank = bach_count * max(0.0, distinctiveness)
        scored.append(ScoredFigure(
            figure=figure,
            bach_count=bach_count,
            bach_pieces=figure.num_pieces,
            baseline_count=baseline_count,
            freq_bach=freq_bach,
            freq_baseline=freq_baseline,
            distinctiveness=distinctiveness,
            rank=rank,
        ))
    scored.sort(key=lambda s: s.rank, reverse=True)
    return scored
