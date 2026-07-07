"""Rerun gesture extraction from the .note samples (no DB) -> vocab/*_gestures.yaml.

Musical analysis reads samples/ (see samples/README.md); this mines the opening
head-contour vocabulary straight from those .note files. Per composer: mine 4-6
note opening windows, collapse rhythm variants into one contour, dedup the same
work under two filenames, keep the best-N by recurrence. Contours recurring in
>=2 composers go to shared_gestures.yaml.

    PYTHONPATH=. <barok-venv>/python run_extract_vocab.py [--samples DIR] [--top N]
"""
import argparse
import logging
import os
from typing import Dict, List

import yaml

from pipeline.collect import collapse_by_contour
from pipeline.mine import MinedFigure, mine_openings
from pipeline.notesload import load_openings
from pipeline.opening import PieceOpening
from pipeline.vocab_emit import partition

logger = logging.getLogger("extract_vocab")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SAMPLES = os.path.normpath(os.path.join(_HERE, "..", "samples"))
_VOCAB = os.path.join(_HERE, "vocab")
_COMPOSERS = ("bach", "handel", "telemann", "scarlatti", "vivaldi")
_LENGTHS = (4, 5, 6)   # 4-6 note opening heads
_TOP = 50
_MIN = 2               # a favourite must recur: drop count-1 one-offs


def _dedup(openings: List[PieceOpening]) -> List[PieceOpening]:
    """Drop the same work under two filenames: same key + same opening pitches."""
    seen: set = set()
    out: List[PieceOpening] = []
    for opening in openings:
        key = None if opening.key is None else (opening.key.tonic, opening.key.mode)
        signature = (key, tuple(note.midi for note in opening.notes))
        if signature in seen:
            continue
        seen.add(signature)
        out.append(opening)
    return out


def _mine_composer(samples_dir: str, composer: str, min_count: int,
                   lengths: tuple = _LENGTHS) -> List[MinedFigure]:
    openings = _dedup(load_openings(samples_dir, composer, max(lengths)))
    table, total, skipped = mine_openings(openings, lengths)
    contours = [f for f in collapse_by_contour(table).values() if f.count >= min_count]
    logger.info("%s: %d pieces (%d skipped), %d windows, %d contours (>=%d)",
                composer, len(openings), skipped, total, len(contours), min_count)
    return contours


def _write(doc: Dict, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii") as handle:
        handle.write("# MINED head-gesture vocabulary -- run_extract_vocab.py (from samples/*.note).\n")
        yaml.safe_dump(doc, handle, sort_keys=False, default_flow_style=False, allow_unicode=False)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Mine head-gesture vocab from the .note samples.")
    parser.add_argument("--samples", default=_SAMPLES, help="samples dir (default: repo-root/samples)")
    parser.add_argument("--top", type=int, default=_TOP, help="best-N per file (default: 50)")
    parser.add_argument("--min", type=int, default=_MIN, help="min recurrence (default: 2)")
    parser.add_argument("--lengths", default=",".join(map(str, _LENGTHS)),
                        help="comma-separated opening-window note counts (default: 4,5,6)")
    parser.add_argument("--out", default=_VOCAB,
                        help="output vocab dir (default: gestures/vocab -- the PRODUCTION vocab; "
                             "pass a scratch dir to mine candidates without overwriting it)")
    args = parser.parse_args()
    lengths = tuple(int(x) for x in args.lengths.split(","))
    per_composer = {c: _mine_composer(args.samples, c, args.min, lengths) for c in _COMPOSERS}
    composer_docs, shared_doc = partition(per_composer, args.top)
    for composer, doc in composer_docs.items():
        _write(doc, os.path.join(args.out, f"{composer}_gestures.yaml"))
        logger.info("%s: %d unique gestures", composer, len(doc))
    _write(shared_doc, os.path.join(args.out, "shared_gestures.yaml"))
    logger.info("shared: %d gestures", len(shared_doc))


if __name__ == "__main__":
    main()
