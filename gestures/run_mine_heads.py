"""Mine distinctiveness-scored head-gesture candidates, one file per composer.

Every composer in COMPOSERS is mined the same way (the opening of every piece,
no genre filter) and scored against the pool of all the others, so the files are
comparable by construction. Selecting several composers in the lab yields the
union of their vocabularies.

Run from the gestures/ directory with that directory on PYTHONPATH so the
vendored 'source.*' package and 'pipeline.*' both resolve:

    PYTHONPATH=. <barok-venv>/python run_mine_heads.py

No solver integration; output is per-composer YAML side-files for operator
audition (out/<composer>_head_gestures.yaml).
"""
import os
from typing import List

from pipeline.collect import collect_per_composer
from pipeline.constants import COMPOSERS, TOP_N
from pipeline.distinctiveness import ScoredFigure
from pipeline.emit import write_candidates

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "corpus")
_OUT_DIR = os.path.join(_HERE, "out")


def _report(composer: str, scored: List[ScoredFigure]) -> None:
    print(f"\n== {composer}: {len(scored)} scored (passed favourite gate)")
    print("  rank | own/base | distinct | mode(min/maj) chrom | intervals")
    for figure in scored[:8]:
        modes = figure.figure.mode_distribution
        print(f"  {figure.rank:6.2f} | "
              f"{figure.own_count:3d}/{figure.baseline_count:<3d} | "
              f"d={figure.distinctiveness:+5.2f} | "
              f"{modes.get('minor', 0):2d}/{modes.get('major', 0):<2d} "
              f"c={figure.figure.chromatic_fraction:.2f} | "
              f"{figure.figure.intervals}")


def main() -> None:
    per_composer = collect_per_composer(_CORPUS, COMPOSERS)
    for composer, scored in per_composer.items():
        out_path = os.path.join(_OUT_DIR, f"{composer}_head_gestures.yaml")
        written = write_candidates(scored, out_path, TOP_N, composer)
        _report(composer, scored)
        print(f"  -> wrote {written} candidates to {out_path}")


if __name__ == "__main__":
    main()
