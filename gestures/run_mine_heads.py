"""Milestone-1 walkthrough (gesture_design.md sec.7): mine distinctiveness-scored
head-gesture candidates from Bach subjects vs a multi-composer baseline.

Run from the gestures/ directory with that directory on PYTHONPATH so the
vendored 'source.*' package and 'pipeline.*' both resolve:

    PYTHONPATH=. <barok-venv>/python run_mine_heads.py

No solver integration; output is a YAML side-file for operator audition.
"""
import os
from typing import Dict, List, Tuple

from pipeline.constants import BACH_IMITATIVE_LIKE, HEAD_WINDOW_LENGTHS, TOP_N
from pipeline.corpus_io import open_corpus
from pipeline.distinctiveness import score
from pipeline.emit import write_candidates
from pipeline.fastload import load_openings
from pipeline.mine import MinedFigure, mine_openings

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "corpus")
_OUT = os.path.join(_HERE, "out", "mined_head_gestures.yaml")

# Baroque-only baseline (Bach's contemporaries) so "distinctive vs baseline"
# means distinctively BACH, not merely distinctively Baroque-vs-later-eras.
_BASELINE_DBS: Tuple[str, ...] = (
    "scarlatti", "handel", "vivaldi", "telemann", "purcell", "pachelbel", "corelli", "rameau",
)


def _mine_db(db_name: str, like_patterns) -> Tuple[Dict[str, MinedFigure], int, int, int]:
    open_corpus(os.path.join(_CORPUS, f"{db_name}.db"))
    openings = load_openings(like_patterns, max(HEAD_WINDOW_LENGTHS))
    table, total_windows, skipped = mine_openings(openings, HEAD_WINDOW_LENGTHS)
    return table, total_windows, skipped, len(openings)


def _pool(tables: List[Dict[str, MinedFigure]]) -> Dict[str, MinedFigure]:
    """Merge per-composer baseline tables into one pooled signature table."""
    pooled: Dict[str, MinedFigure] = {}
    for table in tables:
        for signature, figure in table.items():
            existing = pooled.get(signature)
            if existing is None:
                merged = MinedFigure(signature=signature, intervals=figure.intervals)
                pooled[signature] = merged
                existing = merged
            existing.occurrences.extend(figure.occurrences)
            existing.clean_fine.update(figure.clean_fine)
            existing.coarse.update(figure.coarse)
    return pooled


def collect_scored(verbose: bool = True):
    """Mine Bach subjects vs the pooled baseline and return ranked ScoredFigures."""
    if verbose:
        print("== Bach (imitative subjects) ==")
    bach_table, bach_total, bach_skipped, bach_pieces = _mine_db("bach", list(BACH_IMITATIVE_LIKE))
    if verbose:
        print(f"  pieces={bach_pieces} windows={bach_total} skipped={bach_skipped} "
              f"signatures={len(bach_table)}")
    baseline_tables: List[Dict[str, MinedFigure]] = []
    baseline_total = 0
    for db_name in _BASELINE_DBS:
        table, total, skipped, n_pieces = _mine_db(db_name, None)
        baseline_tables.append(table)
        baseline_total += total
        if verbose:
            print(f"== baseline {db_name}: pieces={n_pieces} windows={total} "
                  f"skipped={skipped} signatures={len(table)}")
    baseline_table = _pool(baseline_tables)
    if verbose:
        print(f"== baseline pooled: windows={baseline_total} signatures={len(baseline_table)}")
    return score(bach_table, bach_total, baseline_table, baseline_total)


def main() -> None:
    scored = collect_scored()
    print(f"== scored (passed favourite gate): {len(scored)}")

    written = write_candidates(scored, _OUT, TOP_N)
    print(f"== wrote {written} candidates -> {_OUT}")

    print("\nTop 12 (rank | bach/base counts | distinct | intervals):")
    for scored_figure in scored[:12]:
        print(f"  {scored_figure.rank:7.2f} | "
              f"{scored_figure.bach_count:3d}/{scored_figure.baseline_count:<3d} | "
              f"d={scored_figure.distinctiveness:+5.2f} | "
              f"{scored_figure.figure.intervals}")


if __name__ == "__main__":
    main()
