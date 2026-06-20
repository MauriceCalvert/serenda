"""Smoke run of the head miner against the tiny test corpora.

Subject = bach_mini.db (50 random imitative pieces), baseline = handel_mini.db
(50 random Baroque pieces), built by tools/build_mini.py. Mines ALL pieces in each
(the mini DBs are already curated) and relaxes the favourite gate, since with
only 50 pieces a head rarely recurs >=3 times. Validates the whole
load->slice->scale-degree->signature->distinctiveness->bridge->emit chain on
real data, fast. Not a quality run -- see run_mine_heads.py for the full corpus.

    PYTHONPATH=. <barok-venv>/python run_mini.py
"""
import os

from pipeline.constants import HEAD_WINDOW_LENGTHS, TOP_N
from pipeline.corpus_io import open_corpus
from pipeline.distinctiveness import score
from pipeline.emit import write_candidates
from pipeline.fastload import load_openings
from pipeline.mine import mine_openings

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "corpus")
_OUT = os.path.join(_HERE, "out", "mined_head_gestures_mini.yaml")

# Relaxed gate for the tiny corpus (full run uses the constants.py defaults).
_MINI_MIN_OCCURRENCES = 2
_MINI_MIN_PIECES = 2


def _mine(db_name: str):
    open_corpus(os.path.join(_CORPUS, f"{db_name}.db"))
    openings = load_openings(None, max(HEAD_WINDOW_LENGTHS))
    table, total, skipped = mine_openings(openings, HEAD_WINDOW_LENGTHS)
    print(f"{db_name}: pieces={len(openings)} windows={total} skipped={skipped} "
          f"signatures={len(table)}")
    return table, total


def main() -> None:
    bach_table, bach_total = _mine("bach_mini")
    base_table, base_total = _mine("handel_mini")

    scored = score(
        bach_table, bach_total, base_table, base_total,
        min_occurrences=_MINI_MIN_OCCURRENCES, min_pieces=_MINI_MIN_PIECES,
    )
    print(f"scored (passed relaxed gate): {len(scored)}")

    written = write_candidates(scored, _OUT, TOP_N)
    print(f"wrote {written} candidates -> {_OUT}")

    print("\nTop (rank | bach/base | distinct | intervals):")
    for scored_figure in scored[:15]:
        print(f"  {scored_figure.rank:6.2f} | "
              f"{scored_figure.bach_count:2d}/{scored_figure.baseline_count:<2d} | "
              f"d={scored_figure.distinctiveness:+5.2f} | "
              f"{scored_figure.figure.intervals}")


if __name__ == "__main__":
    main()
