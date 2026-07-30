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

from corpus.pipeline.collect import mine_composer, score_against_others
from corpus.pipeline.constants import TOP_N
from corpus.pipeline.emit import write_candidates

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "..", "corpus"))
_OUT = os.path.join(_HERE, "out", "bach_head_gestures_mini.yaml")

# Relaxed gate for the tiny corpus (full run uses the constants.py defaults).
_MINI_MIN_OCCURRENCES = 2
_MINI_MIN_PIECES = 2


def main() -> None:
    bach = mine_composer(_CORPUS, "bach_mini")
    base = mine_composer(_CORPUS, "handel_mini")
    print(f"bach_mini: windows={bach[1]} signatures={len(bach[0])}")
    print(f"handel_mini: windows={base[1]} signatures={len(base[0])}")

    scored = score_against_others(
        bach, [base],
        min_occurrences=_MINI_MIN_OCCURRENCES, min_pieces=_MINI_MIN_PIECES,
    )
    print(f"scored (passed relaxed gate): {len(scored)}")

    written = write_candidates(scored, _OUT, TOP_N, "bach")
    print(f"wrote {written} candidates -> {_OUT}")

    print("\nTop (rank | own/base | distinct | intervals):")
    for scored_figure in scored[:15]:
        print(f"  {scored_figure.rank:6.2f} | "
              f"{scored_figure.own_count:2d}/{scored_figure.baseline_count:<2d} | "
              f"d={scored_figure.distinctiveness:+5.2f} | "
              f"{scored_figure.figure.intervals}")


if __name__ == "__main__":
    main()
