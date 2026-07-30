"""CLI entry for ``analysis.gesture.gesture_mine`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/gesture/gesture_mine.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import sys
import yaml

from analysis.gesture.gesture_mine import mine_composer, save_grammar


def main() -> None:
    assert len(sys.argv) == 4, "usage: gesture_mine.py <corpus.db> <composer> <out.yaml>"
    save_grammar(mine_composer(sys.argv[1], sys.argv[2]), sys.argv[3])


if __name__ == "__main__":
    main()
