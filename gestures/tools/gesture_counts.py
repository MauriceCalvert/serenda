"""Per-composer reusable-gesture counts by window length and occurrence floor.

For each composer, mines opening windows of 2..8 notes and counts distinct head
gestures (signature = pitch + coarse rhythm, junk-gated) of each length that
recur at least N times, for N in 1..10 -- the data the pool widget's two sliders
('head window' length, 'min gestures' floor) read. A gesture's count == pieces
it opens. Emits JSON: {composer: {pieces, byLength: {L: [N=1..10]}}}.

    PYTHONPATH=. <barok-venv>/python tools/gesture_counts.py
"""
import json
import os
from typing import Dict

import yaml

from pipeline.corpus_io import open_corpus
from pipeline.fastload import load_openings
from pipeline.mine import mine_openings
from pipeline.quality import is_head_candidate

# serenda's own hand-authored vocabulary -- the 'sérenda' home composer.
_HEAD_GESTURES = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "data", "subject_gestures", "head_gestures.yaml",
)

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "..", "corpus")
_COMPOSERS = ("bach", "corelli", "handel", "pachelbel", "purcell",
              "rameau", "scarlatti", "telemann", "vivaldi")
_LENGTHS = tuple(range(2, 9))   # head window: 2..8 notes
_MAX_FLOOR = 10


def main() -> None:
    corpus = os.path.normpath(_CORPUS)
    out: Dict[str, Dict] = {}
    for name in _COMPOSERS:
        open_corpus(os.path.join(corpus, f"{name}.db"))
        openings = load_openings(None, max(_LENGTHS))
        table, _total, skipped = mine_openings(openings, _LENGTHS)
        candidates = [f for f in table.values() if is_head_candidate(f.intervals)]
        by_length: Dict[str, list] = {}
        for length in _LENGTHS:
            occ = [f.count for f in candidates if len(f.intervals) + 1 == length]
            by_length[str(length)] = [
                sum(1 for c in occ if c >= n) for n in range(1, _MAX_FLOOR + 1)
            ]
        out[name] = {"pieces": len(openings) - skipped, "byLength": by_length}

    # 'sérenda': serenda's hand-authored head_gestures.yaml (not mined). These
    # are curated, so no occurrence floor applies -- counts are constant across
    # floors; the head-window slider still selects by note length.
    with open(_HEAD_GESTURES, encoding="ascii") as handle:
        vocab = yaml.safe_load(handle)
    lengths = [len(g["interval_types"]) + 1 for g in vocab.values()]
    by_length = {
        str(length): [lengths.count(length)] * _MAX_FLOOR for length in _LENGTHS
    }
    out["sérenda"] = {"pieces": len(vocab), "byLength": by_length}

    out_dir = os.path.join(_HERE, "..", "out")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "gesture_counts.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(out, handle)
    print(f"wrote {os.path.normpath(out_path)}")
    for name in _COMPOSERS:
        row = out[name]
        at4 = {L: row["byLength"][L][2] for L in ("3", "4", "5", "6")}
        print(f"  {name:<10} pieces={row['pieces']:<5} L3-6 @floor3 = {at4}")


if __name__ == "__main__":
    main()
