"""Per-composer reusable-gesture counts at each occurrence floor (1..10).

For each composer, counts distinct head gestures (signature = pitch + coarse
rhythm, junk-gated) that recur at least N times, for N in 1..10 -- the data the
pool widget's 'min gestures' slider reads. A gesture's count == pieces it opens.
Emits JSON: {composer: {pieces, counts:[N=1..10]}}.

    PYTHONPATH=. <barok-venv>/python tools/gesture_counts.py
"""
import json
import os
from typing import Dict, List

from pipeline.constants import HEAD_WINDOW_LENGTHS
from pipeline.corpus_io import open_corpus
from pipeline.fastload import load_openings
from pipeline.mine import mine_openings
from pipeline.quality import is_head_candidate

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "..", "corpus")
_COMPOSERS = ("bach", "corelli", "handel", "pachelbel", "purcell",
              "rameau", "scarlatti", "telemann", "vivaldi")
_MAX_FLOOR = 10


def main() -> None:
    corpus = os.path.normpath(_CORPUS)
    out: Dict[str, Dict] = {}
    for name in _COMPOSERS:
        open_corpus(os.path.join(corpus, f"{name}.db"))
        openings = load_openings(None, max(HEAD_WINDOW_LENGTHS))
        table, _total, skipped = mine_openings(openings, HEAD_WINDOW_LENGTHS)
        counts = [f.count for f in table.values() if is_head_candidate(f.intervals)]
        by_floor: List[int] = [sum(1 for c in counts if c >= n) for n in range(1, _MAX_FLOOR + 1)]
        out[name] = {"pieces": len(openings) - skipped, "counts": by_floor}
    out_dir = os.path.join(_HERE, "..", "out")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "gesture_counts.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(out, handle)
    print(json.dumps(out))
    print(f"\nwrote {os.path.normpath(out_path)}")


if __name__ == "__main__":
    main()
