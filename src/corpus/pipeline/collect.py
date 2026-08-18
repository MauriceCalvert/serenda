"""Shared per-composer mining helpers: load (.note) -> mine -> collapse -> score.

`collapse_by_contour` is the live entry (run_extract_vocab.py); the score/pool
helpers remain for cross-composer distinctiveness. Every composer is mined the
same way -- the opening of every piece from its .note samples, no genre filter,
coarse rhythm for discovery -- so per-composer distinctiveness is comparable by
construction (the uniform-extraction ruling).
"""
from typing import Dict, List, Tuple

from corpus.pipeline.constants import HEAD_WINDOW_LENGTHS
from corpus.pipeline.distinctiveness import ScoredFigure, score
from corpus.pipeline.mine import MinedFigure, mine_openings
from corpus.pipeline.notesload import load_openings
from corpus.pipeline.quality import is_head_candidate

# A mined signature table paired with the window count it was mined from.
Table = Dict[str, MinedFigure]
CountedTable = Tuple[Table, int]


def mine_composer(
    samples_dir: str,
    composer: str,
    lengths: Tuple[int, ...] = HEAD_WINDOW_LENGTHS,
) -> CountedTable:
    """Mine one composer's opening heads -> (signature table, total windows).

    Analysis reads the .note samples (corpus/samples/README.md), never the DB. Uniform
    path: the opening of every piece, no genre privilege for any composer.
    """
    openings = load_openings(samples_dir, composer, max(lengths))
    table, total, _skipped = mine_openings(openings, lengths)
    return table, total


def collapse_by_contour(table: Table) -> Table:
    """Merge signatures sharing a pitch contour (intervals) into one figure.

    Rhythm variants of one shape collapse into a single contour-keyed figure, so
    a head's reuse is counted across its rhythmic guises -- the right identity
    for the loader pool and the recognise-by-ear comparison, where the entry is
    (interval_types, rhythm) and near-duplicate contours would clutter. Junk
    (pure/excessive repeated-note) figures are dropped here, once.
    """
    merged: Table = {}
    for figure in table.values():
        if not is_head_candidate(figure.intervals):
            continue
        key = str(figure.intervals)
        target = merged.get(key)
        if target is None:
            target = MinedFigure(signature=key, intervals=figure.intervals)
            merged[key] = target
        target.occurrences.extend(figure.occurrences)
        target.clean_fine.update(figure.clean_fine)
        target.coarse.update(figure.coarse)
    return merged


def pool_tables(tables: List[CountedTable]) -> CountedTable:
    """Merge (table, total) pairs into one pooled table + summed window count.

    Pools by the input dict's own key scheme, so it serves both a SHA discovery
    signature and a contour-collapsed key without change.
    """
    pooled: Table = {}
    total = 0
    for table, count in tables:
        total += count
        for signature, figure in table.items():
            target = pooled.get(signature)
            if target is None:
                target = MinedFigure(signature=signature, intervals=figure.intervals)
                pooled[signature] = target
            target.occurrences.extend(figure.occurrences)
            target.clean_fine.update(figure.clean_fine)
            target.coarse.update(figure.coarse)
    return pooled, total


def score_against_others(
    target: CountedTable,
    others: List[CountedTable],
    **gate: int,
) -> List[ScoredFigure]:
    """Rank the target composer's heads vs the pool of all the others."""
    assert others, "need at least one baseline composer to score against"
    target_table, target_total = target
    baseline_table, baseline_total = pool_tables(others)
    return score(target_table, target_total, baseline_table, baseline_total, **gate)


def collect_per_composer(
    corpus_dir: str,
    composers: Tuple[str, ...],
    lengths: Tuple[int, ...] = HEAD_WINDOW_LENGTHS,
    **gate: int,
) -> Dict[str, List[ScoredFigure]]:
    """Mine each composer once, then score each against the pool of the rest.

    Returns composer -> ranked ScoredFigures (best first). Each composer's table
    is mined a single time and reused as both target and baseline member, so the
    cost is one mine per composer, not one per pairing.
    """
    assert len(composers) >= 2, "need >= 2 composers for a cross-composer baseline"
    tables: Dict[str, CountedTable] = {
        composer: mine_composer(corpus_dir, composer, lengths) for composer in composers
    }
    result: Dict[str, List[ScoredFigure]] = {}
    for composer in composers:
        others = [tables[other] for other in composers if other != composer]
        result[composer] = score_against_others(tables[composer], others, **gate)
    return result
