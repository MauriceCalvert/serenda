"""CLI entry for ``analysis.gesture.gesture_ruler`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/gesture/gesture_ruler.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import sys

from analysis.gesture.gesture_ruler import report


def main() -> None:
    assert len(sys.argv) == 4, (
        "usage: gesture_ruler.py <corpus_dir> <composerA> <composerB>"
    )
    sys.stdout.write(report(sys.argv[1], sys.argv[2], sys.argv[3]) + "\n")


if __name__ == "__main__":
    main()
